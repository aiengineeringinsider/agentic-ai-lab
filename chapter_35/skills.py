"""chapter_35/skills.py"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

import yaml


MAX_BODY_BYTES = 64_000


@dataclass(frozen=True, slots=True)
class SkillIndexEntry:
    name: str
    description: str
    path: Path
    body_sha256: str          # pinned at review time


class SkillLoader:
    def __init__(self, root: Path, pins: dict[str, str]):
        self.entries: dict[str, SkillIndexEntry] = {}
        for skill_md in root.glob("*/SKILL.md"):
            text = skill_md.read_text(encoding="utf-8")
            _, front, _body = text.split("---", 2)
            meta = yaml.safe_load(front)
            name = meta["name"]
            if name not in pins:
                continue                       # unreviewed skills never load
            self.entries[name] = SkillIndexEntry(
                name, meta["description"][:300], skill_md, pins[name])

    def index(self) -> str:
        """Level one: what goes into every context."""
        return "\n".join(f"- {e.name}: {e.description}"
                         for e in sorted(self.entries.values(), key=lambda e: e.name))

    def body(self, name: str) -> str:
        """Level two: read only when the model selects the skill."""
        entry = self.entries[name]
        raw = entry.path.read_bytes()
        if len(raw) > MAX_BODY_BYTES:
            raise ValueError(f"skill {name} body too large")
        if sha256(raw).hexdigest() != entry.body_sha256:
            raise ValueError(f"skill {name} changed since review")
        return raw.decode("utf-8")
