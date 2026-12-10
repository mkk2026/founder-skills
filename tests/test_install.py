"""Tests for scripts/install.sh and scripts/uninstall.sh.

Run: python3 -m unittest discover -s tests
Each test uses a throwaway HOME and project folder; your real skill folders are never touched.
"""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
INSTALL = REPO / "scripts" / "install.sh"
UNINSTALL = REPO / "scripts" / "uninstall.sh"
SKILLS = sorted(p.name for p in (REPO / "skills").iterdir() if (p / "SKILL.md").is_file())


class InstallTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.home = Path(self._tmp.name) / "home"
        self.home.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def sh(self, script, *args):
        env = dict(os.environ, HOME=str(self.home))
        proc = subprocess.run(["bash", str(script), *args], env=env, capture_output=True, text=True)
        return proc.returncode, proc.stdout + proc.stderr

    def test_default_installs_agents_and_claude_folders(self):
        # protects: one command reaches Codex/Gemini CLI/Cursor (.agents) and Claude Code (.claude).
        code, output = self.sh(INSTALL)
        self.assertEqual(code, 0, output)
        for folder in (".agents/skills", ".claude/skills"):
            for name in SKILLS:
                installed = self.home / folder / name
                self.assertTrue((installed / "SKILL.md").is_file(), installed)
                self.assertFalse(installed.is_symlink())
                self.assertEqual(
                    (installed / "SKILL.md").read_bytes(), (REPO / "skills" / name / "SKILL.md").read_bytes()
                )
        self.assertFalse((self.home / ".cursor").exists())

    def test_each_named_target(self):
        for target, folder in (("cursor", ".cursor"), ("gemini", ".gemini"), ("codex", ".agents")):
            code, output = self.sh(INSTALL, "--target", target)
            self.assertEqual(code, 0, output)
            self.assertTrue((self.home / folder / "skills" / SKILLS[0] / "SKILL.md").is_file(), target)

    def test_existing_copy_is_not_overwritten_without_force(self):
        own = self.home / ".claude" / "skills" / SKILLS[0]
        own.mkdir(parents=True)
        (own / "SKILL.md").write_text("my own version\n")
        code, output = self.sh(INSTALL, "--target", "claude")
        self.assertEqual(code, 1)
        self.assertIn("already exists", output)
        self.assertEqual((own / "SKILL.md").read_text(), "my own version\n")

    def test_force_keeps_a_backup_outside_the_skills_folder(self):
        # A backup inside skills/ would be discovered as a second copy of the skill.
        own = self.home / ".claude" / "skills" / SKILLS[0]
        own.mkdir(parents=True)
        (own / "SKILL.md").write_text("my own version\n")
        code, output = self.sh(INSTALL, "--target", "claude", "--force")
        self.assertEqual(code, 0, output)
        backups = list((self.home / ".claude" / "skills-backups").iterdir())
        self.assertEqual(len(backups), 1)
        self.assertEqual((backups[0] / "SKILL.md").read_text(), "my own version\n")
        self.assertEqual(sorted(p.name for p in (self.home / ".claude" / "skills").iterdir()), SKILLS)

    def test_dry_run_changes_nothing(self):
        code, output = self.sh(INSTALL, "--dry-run")
        self.assertEqual(code, 0, output)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_project_scope_and_agents_md_pointer_is_idempotent(self):
        project = Path(self._tmp.name) / "proj"
        project.mkdir()
        agents_md = project / "AGENTS.md"
        agents_md.write_text("# Project rules\n")
        args = ("--scope", "project", "--project", str(project), "--target", "agents", "--agents-md", str(agents_md))
        self.assertEqual(self.sh(INSTALL, *args)[0], 0)
        self.assertEqual(self.sh(INSTALL, *args, "--force")[0], 0)
        text = agents_md.read_text()
        self.assertTrue(text.startswith("# Project rules\n"))
        self.assertEqual(text.count("founders-strategy-skill:begin"), 1)
        self.assertIn(f"`.agents/skills/{SKILLS[0]}/SKILL.md`", text)
        self.assertTrue((project / ".agents" / "skills" / SKILLS[0] / "SKILL.md").is_file())
        self.assertFalse((self.home / ".agents").exists())

    def test_uninstall_removes_only_what_install_put_there(self):
        self.assertEqual(self.sh(INSTALL, "--target", "agents")[0], 0)
        handmade = self.home / ".cursor" / "skills" / SKILLS[0]
        handmade.mkdir(parents=True)
        code, output = self.sh(UNINSTALL, "--target", "agents,cursor")
        self.assertEqual(code, 1)
        self.assertFalse((self.home / ".agents" / "skills" / SKILLS[0]).exists())
        self.assertTrue(handmade.exists())
        self.assertIn("not installed by install.sh", output)

    def test_unknown_target_is_usage_error(self):
        self.assertEqual(self.sh(INSTALL, "--target", "nope")[0], 2)


if __name__ == "__main__":
    unittest.main()
