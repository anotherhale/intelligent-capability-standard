import tempfile
import unittest
from pathlib import Path

from athena.config import PANTHEON_SKILLS
from athena.skills import SkillRegistry
from athena.tests import REPO_ROOT


class SkillRegistryTests(unittest.TestCase):
    def test_all_nine_pantheon_skills_are_discoverable_in_the_repository(self):
        registry = SkillRegistry.discover(REPO_ROOT / ".agents" / "skills")
        problems = registry.validate(PANTHEON_SKILLS)
        self.assertEqual(problems, [], f"skill problems: {problems}")
        for name in PANTHEON_SKILLS:
            self.assertIn(name, registry.names())

    def test_missing_skill_is_reported_not_silently_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = SkillRegistry.discover(Path(tmp))
            problems = registry.validate(PANTHEON_SKILLS)
            self.assertEqual(len(problems), len(PANTHEON_SKILLS))
            self.assertTrue(all("missing required skill" in p for p in problems))

    def test_skill_without_description_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "athena-coordination"
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text("---\nname: athena-coordination\n---\n", encoding="utf-8")
            registry = SkillRegistry.discover(tmp)
            problems = registry.validate(("athena-coordination",))
            self.assertTrue(any("no description" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
