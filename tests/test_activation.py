"""Tests for the offline parts of scripts/run-activation.py (no agent is called).

Run: python3 -m unittest discover -s tests
"""

import contextlib
import importlib.util
import io
import json
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "run-activation.py"
spec = importlib.util.spec_from_file_location("run_activation", SCRIPT)
ra = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ra)

SKILLS = ["founders-strategy", "product-discovery"]


def ev(item):
    return {"type": "item.completed", "item": item}


class DetectionTests(unittest.TestCase):
    def test_command_reading_skill_counts(self):
        events = [ev({"type": "command_execution",
                      "command": "/bin/zsh -lc 'sed -n 1,200p .agents/skills/founders-strategy/SKILL.md'"})]
        self.assertEqual(ra.skills_loaded(events, SKILLS), ["founders-strategy"])

    def test_mention_in_message_or_output_does_not_count(self):
        # no_claim: the agent saying a skill's name is not the agent loading it.
        events = [
            ev({"type": "agent_message", "text": "I could use founders-strategy/SKILL.md here."}),
            ev({"type": "command_execution", "command": "ls -R",
                "aggregated_output": ".agents/skills/founders-strategy/SKILL.md"}),
        ]
        self.assertEqual(ra.skills_loaded(events, SKILLS), [])

    def test_nested_file_read_tool_counts(self):
        events = [{"type": "item.started", "item": {"type": "mcp_tool_call",
                   "arguments": {"path": "/w/.agents/skills/product-discovery/SKILL.md"}}}]
        self.assertEqual(ra.skills_loaded(events, SKILLS), ["product-discovery"])

    def test_judge(self):
        self.assertTrue(ra.judge("founders-strategy", ["founders-strategy"])[0])
        self.assertFalse(ra.judge("founders-strategy", [])[0])
        self.assertTrue(ra.judge(None, [])[0])
        self.assertFalse(ra.judge(None, ["founders-strategy"])[0])

    def test_parse_jsonl_counts_bad_lines(self):
        events, bad = ra.parse_jsonl('{"type":"a"}\nnot json\n\n{"type":"b"}\n')
        self.assertEqual([e["type"] for e in events], ["a", "b"])
        self.assertEqual(bad, 1)


class ConfigModelTests(unittest.TestCase):
    def test_reads_top_level_model_only(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / "config.toml").write_text('approval = "never"\nmodel = "m-1"\n[profiles.x]\nmodel = "m-2"\n')
            self.assertEqual(ra.config_model(home), "m-1")
            (home / "config.toml").write_text('[profiles.x]\nmodel = "m-2"\n')
            self.assertIsNone(ra.config_model(home))
            self.assertIsNone(ra.config_model(home / "missing"))

    def test_model_flag_is_passed(self):
        cmd = ra.codex_command("codex", Path("/w"), "hi", False, "m-1")
        self.assertEqual(cmd[-3:], ["--model", "m-1", "hi"])


class CasesFileTests(unittest.TestCase):
    def test_shipped_cases_are_valid_and_balanced(self):
        cases = ra.load_cases(ra.DEFAULT_CASES)
        skills = ra.pack_skills(ra.REPO_ROOT)
        self.assertTrue({c["expect"] for c in cases if c["expect"]} <= set(skills))
        self.assertGreaterEqual(sum(c["expect"] is None for c in cases), 5, "need negative cases")

    def test_dry_run_makes_no_calls(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ra.main(["--dry-run", "--limit", "2", "--binary", "definitely-not-installed"])
        self.assertEqual(code, 0)
        self.assertIn("dry run: 2 case(s)", out.getvalue())


class IsolationTests(unittest.TestCase):
    def test_codex_env_hides_personal_files(self):
        import tempfile
        with tempfile.TemporaryDirectory() as real, tempfile.TemporaryDirectory() as tmp:
            Path(real, "auth.json").write_text("{}")
            Path(real, "AGENTS.md").write_text("private")
            Path(real, "memories").mkdir()
            env = ra.isolated_codex_env(Path(tmp), real)
            fake = Path(env["CODEX_HOME"])
            self.assertEqual(sorted(p.name for p in fake.iterdir()), ["auth.json"])
            self.assertTrue((fake / "auth.json").is_symlink())
            self.assertNotEqual(env["HOME"], str(Path.home()))


class ClaudeAdapterTests(unittest.TestCase):
    def test_skill_tool_input_counts(self):
        event = {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Skill", "input": {"skill": "product-discovery"}}]}}
        self.assertEqual(ra.skills_loaded([event], SKILLS), ["product-discovery"])

    def test_skill_name_in_text_does_not_count(self):
        event = {"type": "assistant", "message": {"content": [
            {"type": "text", "text": "I could use founders-strategy here."}]}}
        self.assertEqual(ra.skills_loaded([event], SKILLS), [])

    def test_claude_command_shape(self):
        cmd = ra.claude_command("claude", "hello", model="m1")
        self.assertEqual(cmd[:5], ["claude", "-p", "--output-format", "stream-json", "--verbose"])
        self.assertIn("m1", cmd)
        self.assertEqual(cmd[-1], "hello")

    def test_collision_detects_different_user_copy(self):
        import os, tempfile
        with tempfile.TemporaryDirectory() as home:
            old = os.environ.get("HOME")
            os.environ["HOME"] = home
            try:
                self.assertEqual(ra.user_skill_collisions(["founders-strategy"]), [])
                d = Path(home) / ".claude" / "skills" / "founders-strategy"
                d.mkdir(parents=True)
                (d / "SKILL.md").write_text("old copy")
                self.assertEqual(ra.user_skill_collisions(["founders-strategy"]), ["founders-strategy"])
                (d / "SKILL.md").write_bytes((ra.REPO_ROOT / "skills" / "founders-strategy" / "SKILL.md").read_bytes())
                self.assertEqual(ra.user_skill_collisions(["founders-strategy"]), [])
            finally:
                if old is None:
                    del os.environ["HOME"]
                else:
                    os.environ["HOME"] = old


SCEN = Path(__file__).resolve().parent.parent / "scripts" / "run-scenarios.py"
_sspec = importlib.util.spec_from_file_location("run_scenarios", SCEN)
rs = importlib.util.module_from_spec(_sspec)
_sspec.loader.exec_module(rs)


class ScenarioRunnerTests(unittest.TestCase):
    def test_every_shipped_scenario_parses(self):
        paths = sorted(rs.SCENARIOS.glob("*/*.md"))
        self.assertGreaterEqual(len(paths), 10)
        skills = set(ra.pack_skills(ra.REPO_ROOT))
        for path in paths:
            s = rs.load(path)
            self.assertTrue(s["prompt"], path)
            self.assertTrue(s["must"] and s["must_not"] and s["rubric"], path)
            self.assertIn(s["skill"], skills, path)
            if s["fixture"]:
                self.assertTrue((ra.REPO_ROOT / s["fixture"]).is_dir(), path)

    def test_missing_prompt_is_rejected(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "x.md"
            p.write_text("## Must\nthing\n")
            with self.assertRaises(rs.ra.CannotRun):
                rs.load(p)

    def test_dry_run_makes_no_calls(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = rs.main(["--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("no agent calls made", out.getvalue())


if __name__ == "__main__":
    unittest.main()
