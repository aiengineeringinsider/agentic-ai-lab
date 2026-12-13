from __future__ import annotations

"""Progressive disclosure for skills and tools (Chapter 35, 2027 edition).

A large capability catalogue cannot sit in the context window. The registry
keeps only one-line metadata resident, loads a skill body on demand, and
refuses to load any skill whose content no longer matches its pinned hash.
The tool index does the same for tool schemas: the model searches first and
only the matching definitions are injected.
"""

import hashlib
import math
import re
from dataclasses import dataclass, field


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _tokens(text: str) -> int:
    return max(1, len(text) // 4)


@dataclass(frozen=True, slots=True)
class SkillManifest:
    name: str
    description: str          # level 1: always resident, one line
    body: str                 # level 2: instructions, loaded on demand
    pinned_sha256: str        # recorded at review time
    resources: tuple[str, ...] = ()   # level 3: files read only if needed


class SkillIntegrityError(RuntimeError):
    pass


@dataclass(slots=True)
class SkillRegistry:
    budget_tokens: int                       # ceiling for loaded skill bodies
    _skills: dict[str, SkillManifest] = field(default_factory=dict)
    _loaded: dict[str, int] = field(default_factory=dict)

    def register(self, manifest: SkillManifest) -> None:
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", manifest.name):
            raise ValueError(f"invalid skill name {manifest.name!r}")
        if len(manifest.description) > 1024:
            raise ValueError("description is metadata, keep it short")
        self._skills[manifest.name] = manifest

    def metadata_block(self) -> str:
        """The only skill text that is always in context."""
        return "\n".join(f"- {s.name}: {s.description}"
                         for s in sorted(self._skills.values(), key=lambda s: s.name))

    def load(self, name: str) -> str:
        skill = self._skills[name]
        if _hash(skill.body) != skill.pinned_sha256:
            raise SkillIntegrityError(f"{name} changed since review")
        if name in self._loaded:
            return skill.body
        cost = _tokens(skill.body)
        if self.loaded_tokens() + cost > self.budget_tokens:
            raise MemoryError(f"loading {name} exceeds skill budget")
        self._loaded[name] = cost
        return skill.body

    def unload(self, name: str) -> None:
        self._loaded.pop(name, None)

    def loaded_tokens(self) -> int:
        return sum(self._loaded.values())


@dataclass(frozen=True, slots=True)
class ToolDef:
    name: str
    description: str
    schema_tokens: int


class ToolSearchIndex:
    """Deferred tool loading: search by intent, inject only the top matches."""

    def __init__(self, tools: list[ToolDef], always_loaded: set[str] | None = None) -> None:
        self._tools = {t.name: t for t in tools}
        self._always = always_loaded or set()
        self._df: dict[str, int] = {}
        self._docs = {t.name: self._terms(f"{t.name} {t.description}") for t in tools}
        for terms in self._docs.values():
            for term in set(terms):
                self._df[term] = self._df.get(term, 0) + 1

    @staticmethod
    def _terms(text: str) -> list[str]:
        return re.findall(r"[a-z0-9]+", text.lower().replace("_", " "))

    def search(self, query: str, k: int = 3) -> list[ToolDef]:
        n = len(self._docs)
        q = set(self._terms(query))
        scored = []
        for name, terms in self._docs.items():
            score = sum(math.log(1 + n / self._df[t]) for t in q if t in terms)
            if score > 0:
                scored.append((score, name))
        scored.sort(key=lambda pair: (-pair[0], pair[1]))
        return [self._tools[name] for _, name in scored[:k]]

    def context_cost(self, selected: list[ToolDef]) -> int:
        names = {t.name for t in selected} | self._always
        return sum(self._tools[n].schema_tokens for n in names)

    def full_catalogue_cost(self) -> int:
        return sum(t.schema_tokens for t in self._tools.values())
