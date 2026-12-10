"""Regression tests for scripts/validate.py and scripts/sync-shared.py.

Run: python3 -m unittest discover -s tests
Each test builds a throwaway repo in a temp folder; the real repo is never touched.
"""

import contextlib
import importlib.util
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validate = _load("validate", "validate.py")
sync_shared = _load("sync_shared", "sync-shared.py")


def run(main, root: Path) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(["--root", str(root)])
    return code, out.getvalue() + err.getvalue()


class PackTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "shared").mkdir()
        (self.root / "shared" / "operating-contract.md").write_text("# Contract\nrule one\n")
        (self.root / "shared" / "glossary.md").write_text("# Glossary\nterm\n")
        for name in ("alpha", "beta"):
            (self.root / "skills" / name).mkdir(parents=True)
            (self.root / "skills" / name / "SKILL.md").write_text(
                f"---\nname: {name}\ndescription: Use when testing {name}.\n---\n"
            )

    def tearDown(self):
        self._tmp.cleanup()

    def synced(self):
        code, _ = run(sync_shared.main, self.root)
        self.assertEqual(code, 0)


class ValidateTests(PackTestCase):
    def test_clean_tree_passes(self):
        # protects: in-sync copies are accepted. fails_when: a correct tree reports drift.
        self.synced()
        code, output = run(validate.main, self.root)
        self.assertEqual(code, 0, output)
        self.assertIn("OK: 2 skill(s), 2 shared file(s)", output)
        self.assertIn("OK drift:", output)

    def test_edited_copy_fails_and_names_file(self):
        # protects: drift is caught. no_claim: this is a byte check, not a meaning check.
        self.synced()
        copy = self.root / "skills" / "beta" / "references" / "glossary.md"
        copy.write_text("# Glossary\nterm edited\n")
        code, output = run(validate.main, self.root)
        self.assertEqual(code, 1)
        self.assertIn("skills/beta/references/glossary.md: differs", output)
        self.assertNotIn("skills/alpha", output)

    def test_missing_copy_fails_and_names_file(self):
        self.synced()
        (self.root / "skills" / "alpha" / "references" / "operating-contract.md").unlink()
        code, output = run(validate.main, self.root)
        self.assertEqual(code, 1)
        self.assertIn("skills/alpha/references/operating-contract.md: missing", output)

    def test_symlinked_copy_fails(self):
        # An installed skill cannot follow a link back into the repo, even if the bytes match.
        self.synced()
        copy = self.root / "skills" / "alpha" / "references" / "glossary.md"
        copy.unlink()
        os.symlink(self.root / "shared" / "glossary.md", copy)
        code, output = run(validate.main, self.root)
        self.assertEqual(code, 1)
        self.assertIn("is a symlink", output)

    def test_folder_without_skill_md_is_not_a_skill(self):
        (self.root / "skills" / "notes").mkdir()
        self.synced()
        self.assertFalse((self.root / "skills" / "notes" / "references").exists())
        self.assertEqual(run(validate.main, self.root)[0], 0)

    def test_no_shared_folder_cannot_run(self):
        # protects: cannot-run is never reported as a pass.
        for path in (self.root / "shared").iterdir():
            path.unlink()
        (self.root / "shared").rmdir()
        code, output = run(validate.main, self.root)
        self.assertEqual(code, 2)
        self.assertIn("CANNOT RUN", output)

    def test_empty_shared_folder_cannot_run(self):
        for path in (self.root / "shared").iterdir():
            path.unlink()
        self.assertEqual(run(validate.main, self.root)[0], 2)

    def test_no_skills_cannot_run(self):
        for name in ("alpha", "beta"):
            (self.root / "skills" / name / "SKILL.md").unlink()
        self.assertEqual(run(validate.main, self.root)[0], 2)


class FrontmatterTests(PackTestCase):
    def write_skill(self, text: str, name: str = "alpha"):
        (self.root / "skills" / name / "SKILL.md").write_text(text)
        self.synced()
        return run(validate.main, self.root)

    def test_extra_key_fails(self):
        # protects: frontmatter stays to the two fields every agent reads.
        code, output = self.write_skill("---\nname: alpha\ndescription: d\nallowed-tools: Bash\n---\n")
        self.assertEqual(code, 1)
        self.assertIn("remove allowed-tools", output)

    def test_name_must_match_folder(self):
        code, output = self.write_skill("---\nname: other\ndescription: d\n---\n")
        self.assertEqual(code, 1)
        self.assertIn("must match folder 'alpha'", output)

    def test_missing_description_fails(self):
        code, output = self.write_skill("---\nname: alpha\n---\n")
        self.assertEqual(code, 1)
        self.assertIn("missing description", output)

    def test_long_description_fails(self):
        code, output = self.write_skill("---\nname: alpha\ndescription: " + "x" * 1025 + "\n---\n")
        self.assertEqual(code, 1)
        self.assertIn("max 1024", output)

    def test_multiline_frontmatter_fails(self):
        code, output = self.write_skill("---\nname: alpha\ndescription: >\n  folded\n---\n")
        self.assertEqual(code, 1)
        self.assertIn("unsupported frontmatter line", output)

    def test_no_frontmatter_fails(self):
        code, output = self.write_skill("# Alpha\n")
        self.assertEqual(code, 1)
        self.assertIn("frontmatter", output)


class PortabilityTests(PackTestCase):
    def body(self, text: str):
        (self.root / "skills" / "alpha" / "SKILL.md").write_text(
            "---\nname: alpha\ndescription: Use when testing alpha.\n---\n" + text
        )
        self.synced()
        return run(validate.main, self.root)

    def test_vendor_name_fails_with_line(self):
        code, output = self.body("Open Claude Code and run it.\n")
        self.assertEqual(code, 1)
        self.assertIn("SKILL.md:5: names a vendor product 'Claude'", output)

    def test_vendor_name_in_reference_fails(self):
        ref = self.root / "skills" / "alpha" / "references" / "notes.md"
        ref.parent.mkdir()
        ref.write_text("Works best in Cursor.\n")
        code, output = self.body("")
        self.assertEqual(code, 1)
        self.assertIn("notes.md:1: names a vendor product 'Cursor'", output)

    def test_slash_command_fails(self):
        code, output = self.body("Then run /write-skill to finish.\n")
        self.assertEqual(code, 1)
        self.assertIn("slash command '/write-skill'", output)

    def test_instruction_file_names_and_paths_pass(self):
        # no_claim: file names like CLAUDE.md / GEMINI.md and relative paths are not vendor prose.
        code, output = self.body(
            "Read AGENTS.md, CLAUDE.md or GEMINI.md. See references/x.md and/or templates/.\n"
            "Now / next / later. Use `/path/to/file` only as an example path.\n"
        )
        self.assertEqual(code, 0, output)


class SyncTests(PackTestCase):
    def test_sync_output_satisfies_validator(self):
        self.synced()
        for name in ("alpha", "beta"):
            for source in (self.root / "shared").iterdir():
                copy = self.root / "skills" / name / "references" / source.name
                self.assertEqual(copy.read_bytes(), source.read_bytes())

    def test_second_run_changes_nothing(self):
        self.synced()
        code, output = run(sync_shared.main, self.root)
        self.assertEqual(code, 0)
        self.assertIn("no changes", output)

    def test_sync_repairs_edit_and_symlink(self):
        self.synced()
        edited = self.root / "skills" / "alpha" / "references" / "glossary.md"
        edited.write_text("drifted\n")
        linked = self.root / "skills" / "beta" / "references" / "glossary.md"
        linked.unlink()
        os.symlink(self.root / "shared" / "glossary.md", linked)
        code, output = run(sync_shared.main, self.root)
        self.assertEqual(code, 0)
        self.assertIn("2 file(s) written", output)
        self.assertFalse(linked.is_symlink())
        self.assertEqual(run(validate.main, self.root)[0], 0)

    def test_sync_leaves_skill_own_references_alone(self):
        own = self.root / "skills" / "alpha" / "references" / "playbook.md"
        own.parent.mkdir()
        own.write_text("skill-specific\n")
        self.synced()
        self.assertEqual(own.read_text(), "skill-specific\n")

    def test_sync_cannot_run_without_shared(self):
        for path in (self.root / "shared").iterdir():
            path.unlink()
        (self.root / "shared").rmdir()
        self.assertEqual(run(sync_shared.main, self.root)[0], 2)


class Phase8CheckTests(PackTestCase):
    """New checks: links, size, stale, secrets, private, coverage."""

    def fails_with(self, text):
        code, output = run(validate.main, self.root)
        self.assertEqual(code, 1, output)
        self.assertIn(text, output)

    def test_broken_reference_link_fails(self):
        self.synced()
        skill = self.root / "skills" / "alpha" / "SKILL.md"
        skill.write_text(skill.read_text() + "Read `references/missing.md` first.\n")
        self.fails_with("'references/missing.md' does not exist in skills/alpha/")

    def test_existing_reference_link_passes(self):
        self.synced()
        skill = self.root / "skills" / "alpha" / "SKILL.md"
        skill.write_text(skill.read_text() + "Read `references/glossary.md`.\n")
        code, output = run(validate.main, self.root)
        self.assertEqual(code, 0, output)

    def test_long_body_fails(self):
        self.synced()
        skill = self.root / "skills" / "beta" / "SKILL.md"
        skill.write_text(skill.read_text() + "line\n" * (validate.BODY_LIMIT + 1))
        self.fails_with("skills/beta/SKILL.md: body is")

    def test_stale_shared_copy_fails(self):
        self.synced()
        stale = self.root / "skills" / "alpha" / "references" / "old.md"
        stale.write_text("<!-- Source: `shared/old.md` -->\n# Old\n")
        self.fails_with("copy of shared/old.md, which no longer exists")

    def test_secret_fails_outside_tests_only(self):
        self.synced()
        fake = "AKIA" + "ABCDEFGHIJKLMNOP"
        (self.root / "notes.md").write_text(f"key {fake}\n")
        self.fails_with("notes.md:1: looks like a AWS access key")
        (self.root / "notes.md").unlink()
        (self.root / "tests").mkdir()
        (self.root / "tests" / "fixture.md").write_text(f"key {fake}\n")
        code, output = run(validate.main, self.root)
        self.assertEqual(code, 0, output)

    def test_private_term_fails_and_private_dir_is_skipped(self):
        self.synced()
        private = self.root / "context-packs" / "private"
        private.mkdir(parents=True)
        (private / "private-terms.txt").write_text("# names\nZorblax Ltd\n")
        (private / "company.md").write_text("Zorblax Ltd is ours\n")
        code, output = run(validate.main, self.root)
        self.assertEqual(code, 0, output)
        skill = self.root / "skills" / "alpha" / "SKILL.md"
        skill.write_text(skill.read_text() + "Built for zorblax ltd.\n")
        self.fails_with("skills/alpha/SKILL.md")

    def test_raw_agent_output_is_not_scanned(self):
        self.synced()
        private = self.root / "context-packs" / "private"
        private.mkdir(parents=True)
        (private / "private-terms.txt").write_text("Zorblax\n")
        raw = self.root / "evals" / "results" / "run1" / "raw"
        raw.mkdir(parents=True)
        (raw / "case.jsonl").write_text('{"cwd": "/home/zorblax"}\n')
        self.assertEqual(validate.check_private(self.root), [])
        (raw.parent / "summary.md").write_text("zorblax\n")
        self.assertEqual(len(validate.check_private(self.root)), 1)

    def test_coverage_requires_scenarios_and_cases(self):
        self.synced()
        (self.root / "evals" / "activation").mkdir(parents=True)
        (self.root / "evals" / "activation" / "cases.jsonl").write_text(
            '{"id":"a1","prompt":"p","expect":"alpha"}\n'
        )
        self.fails_with("evals/scenarios/alpha/: no scenario")
        code, output = run(validate.main, self.root)
        self.assertIn("fewer than 2 positive cases for alpha", output)
        for name in ("alpha", "beta"):
            d = self.root / "evals" / "scenarios" / name
            d.mkdir(parents=True)
            (d / "one.md").write_text("## Prompt\nhi\n")
        lines = "".join(f'{{"id":"{n}{i}","prompt":"p","expect":"{n}"}}\n' for n in ("alpha", "beta") for i in (1, 2))
        (self.root / "evals" / "activation" / "cases.jsonl").write_text(lines)
        code, output = run(validate.main, self.root)
        self.assertEqual(code, 0, output)


if __name__ == "__main__":
    unittest.main()
