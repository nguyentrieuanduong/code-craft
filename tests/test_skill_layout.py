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
