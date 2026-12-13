"""chapter_33/compaction.py

Compaction is a write to memory, so it obeys the same provenance rules as any
other write. Untrusted text may be summarised, but the summary inherits the
least trusted label of anything it was built from.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum


class Trust(IntEnum):
    UNTRUSTED = 0      # web pages, inbound email, third-party tool output
    INTERNAL = 1       # our own stores and verified tool results
    OPERATOR = 2       # goal, constraints, and policy from the principal


@dataclass(frozen=True, slots=True)
class Segment:
    text: str
    tokens: int
    trust: Trust
    kind: str                       # "goal", "decision", "tool_result", "turn"


@dataclass(slots=True)
class CompactState:
    decisions: list[str] = field(default_factory=list)
    open_items: list[str] = field(default_factory=list)
    facts: list[tuple[str, str]] = field(default_factory=list)   # (fact, source)
    failed_approaches: list[str] = field(default_factory=list)
    trust: Trust = Trust.OPERATOR


class Compactor:
    def __init__(self, extractor, budget_tokens: int, keep_recent: int = 6) -> None:
        self._extract = extractor           # model call returning CompactState fields
        self._budget = budget_tokens
        self._keep_recent = keep_recent

    def compact(self, segments: list[Segment], state: CompactState) -> tuple[list[Segment], CompactState]:
        pinned = [s for s in segments if s.kind in ("goal", "decision")]
        recent = [s for s in segments if s.kind not in ("goal", "decision")][-self._keep_recent:]
        older = [s for s in segments if s not in pinned and s not in recent]

        if not older:
            return segments, state

        # Structured extraction copies fields forward instead of re-paraphrasing
        # the previous summary, which is what stops drift across compactions.
        extracted = self._extract(older, previous=state)
        merged = CompactState(
            decisions=state.decisions + extracted.decisions,
            open_items=extracted.open_items,              # replaced, not appended
            facts=state.facts + extracted.facts,
            failed_approaches=state.failed_approaches + extracted.failed_approaches,
            # The summary is only as trusted as its least trusted input.
            trust=min([state.trust, *[s.trust for s in older]]),
        )

        kept = pinned + recent
        if sum(s.tokens for s in kept) > self._budget:
            raise RuntimeError("pinned plus recent exceed budget; split the task")
        return kept, merged
