"""Moved writing-skills material resolves from its new location."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "writing-skills"
REFERENCES = SKILL_DIR / "references"


class WritingSkillsLayoutTest(unittest.TestCase):
    def test_skill_references_resolve(self):
        text = (SKILL_DIR / "SKILL.md").read_text()
        cited = set(re.findall(r"references/[\w.-]+\.(?:md|dot)", text))
        self.assertTrue(cited)
        for path in sorted(cited):
            with self.subTest(path=path):
                self.assertTrue((SKILL_DIR / path).is_file())

    def test_moved_files_live_in_references(self):
        for name in (
            "anthropic-best-practices.md",
            "persuasion-principles.md",
            "testing-skills-with-subagents.md",
            "graphviz-conventions.dot",
            "CLAUDE_MD_TESTING.md",
            "discovery.md",
            "flowcharts.md",
        ):
            with self.subTest(name=name):
                self.assertTrue((REFERENCES / name).is_file())
                self.assertFalse((SKILL_DIR / name).exists())
        self.assertFalse((SKILL_DIR / "examples").exists())

    def test_sibling_mentions_resolve(self):
        guide = (REFERENCES / "testing-skills-with-subagents.md").read_text()
        self.assertIn("See CLAUDE_MD_TESTING.md in this directory", guide)
        self.assertNotIn("examples/", guide)
        self.assertIn("persuasion-principles.md (in this directory)", guide)
        self.assertIn("\n## Testing by skill type\n", guide)
        self.assertIn("\n## Bulletproofing examples\n", guide)
        self.assertNotIn("see Testing section below", guide)
        flowcharts = (REFERENCES / "flowcharts.md").read_text()
        self.assertIn("`graphviz-conventions.dot` in this directory", flowcharts)
        self.assertIn("from the writing-skills directory, run `render-graphs.js`", flowcharts)

    def test_renderer_stays_at_skill_root(self):
        self.assertTrue((SKILL_DIR / "render-graphs.js").is_file())


class CodeReviewRefCommandTest(unittest.TestCase):
    """The ref check resolves an annotated tag to its commit (review round 1, #5)."""

    def ref_command(self):
        text = (ROOT / "skills" / "code-review" / "SKILL.md").read_text()
        bullet = re.search(r"- \*\*Before tests or probes,\*\*(.*?)(?=\n- )", text, re.S).group(1)
        commands = [c for c in re.findall(r"`([^`]*<ref>[^`]*)`", " ".join(bullet.split()))]
        self.assertEqual(len(commands), 1, commands)
        return commands[0]

    def test_command_resolves_an_annotated_tag_to_head(self):
        import shlex
        import shutil
        import subprocess
        import tempfile

        repo = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, repo, ignore_errors=True)

        def git(*args):
            return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()

        git("init", "-q")
        git("config", "user.email", "eval@example.com")
        git("config", "user.name", "Eval Fixture")
        git("config", "commit.gpgsign", "false")
        git("config", "tag.gpgsign", "false")
        (repo / "a.txt").write_text("a\n")
        git("add", "a.txt")
        git("commit", "-qm", "first")
        git("tag", "-a", "v1.0.0", "-m", "release v1.0.0")
        head = git("rev-parse", "HEAD")
        self.assertNotEqual(git("rev-parse", "v1.0.0"), head)
        command = self.ref_command().replace("<ref>", "v1.0.0")
        words = shlex.split(command)
        self.assertEqual(words[:2], ["git", "rev-parse"])
        self.assertEqual(git(*words[1:]), head)
