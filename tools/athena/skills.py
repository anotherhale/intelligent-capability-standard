"""Discovery and validation of the Pantheon skill registry."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .errors import ConfigError


@dataclass
class Skill:
    name: str
    directory: str
    path: str
    description: str
    bytes: int

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "directory": self.directory,
            "path": self.path,
            "description": self.description,
            "bytes": self.bytes,
        }


def _parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip().strip("\"'")
    return fields


class SkillRegistry:
    def __init__(self, skills: dict[str, Skill]):
        self.skills = skills

    @classmethod
    def discover(cls, skills_dir: str | Path) -> "SkillRegistry":
        root = Path(skills_dir)
        found: dict[str, Skill] = {}
        if root.is_dir():
            for skill_file in sorted(root.glob("*/SKILL.md")):
                text = skill_file.read_text(encoding="utf-8")
                meta = _parse_frontmatter(text)
                name = meta.get("name") or skill_file.parent.name
                found[name] = Skill(
                    name=name,
                    directory=skill_file.parent.name,
                    path=str(skill_file),
                    description=meta.get("description", ""),
                    bytes=len(text.encode("utf-8")),
                )
        return cls(found)

    def validate(self, required: tuple[str, ...]) -> list[str]:
        problems: list[str] = []
        for name in required:
            skill = self.skills.get(name)
            if skill is None:
                problems.append(f"missing required skill: {name}")
                continue
            if not skill.description:
                problems.append(f"skill {name} has no description")
            if skill.bytes == 0:
                problems.append(f"skill {name} is empty")
        return problems

    def assert_ready(self, required: tuple[str, ...]) -> "SkillRegistry":
        problems = self.validate(required)
        if problems:
            raise ConfigError("; ".join(problems))
        return self

    def names(self) -> list[str]:
        return sorted(self.skills)
