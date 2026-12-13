from __future__ import annotations

"""Long-horizon agent harness primitives (Chapter 33, 2027 edition).

Three mechanisms keep a run that lasts hours coherent and recoverable:

* CompactionPolicy rewrites the working context before it saturates, keeping
  pinned items and recent turns verbatim and replacing the middle with a
  summary that records what was dropped.
* ProgressLedger is the external, structured memory a fresh context window
  reads first, so a restarted or compacted run resumes instead of restarting.
* LeaseGuard ensures exactly one worker owns a run at a time, so a slow
  worker that lost its lease cannot write over a newer worker's progress.
"""

import json
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable


@dataclass(frozen=True, slots=True)
class ContextItem:
    kind: str                 # "system", "goal", "turn", "observation", "summary"
    text: str
    tokens: int
    pinned: bool = False      # never compacted: goal, constraints, ledger head


@dataclass(frozen=True, slots=True)
class CompactionResult:
    items: tuple[ContextItem, ...]
    tokens_before: int
    tokens_after: int
    dropped: int


class CompactionPolicy:
    """Compact at a fill threshold, well before the window is full.

    Compacting at 100 percent forces the summary to be written by a model
    that is already degraded by a saturated window. Compacting early keeps
    the summariser inside its reliable operating range.
    """

    def __init__(self, window_tokens: int, trigger_ratio: float = 0.70,
                 keep_recent: int = 6,
                 summarise: Callable[[list[ContextItem]], str] | None = None) -> None:
        if not 0.3 <= trigger_ratio <= 0.9:
            raise ValueError("trigger_ratio outside the safe band 0.3 to 0.9")
        self.window = window_tokens
        self.trigger = trigger_ratio
        self.keep_recent = keep_recent
        self._summarise = summarise or self._default_summary

    def should_compact(self, items: list[ContextItem]) -> bool:
        return sum(i.tokens for i in items) >= self.window * self.trigger

    def compact(self, items: list[ContextItem]) -> CompactionResult:
        before = sum(i.tokens for i in items)
        pinned = [i for i in items if i.pinned]
        loose = [i for i in items if not i.pinned]
        recent = loose[-self.keep_recent:] if self.keep_recent else []
        middle = loose[: len(loose) - len(recent)]
        if not middle:
            return CompactionResult(tuple(items), before, before, 0)

        text = self._summarise(middle)
        summary = ContextItem(kind="summary", text=text,
                              tokens=max(1, len(text) // 4))
        kept = tuple(pinned + [summary] + recent)
        after = sum(i.tokens for i in kept)
        return CompactionResult(kept, before, after, len(middle))

    @staticmethod
    def _default_summary(items: list[ContextItem]) -> str:
        kinds: dict[str, int] = {}
        for item in items:
            kinds[item.kind] = kinds.get(item.kind, 0) + 1
        counts = ", ".join(f"{k}={v}" for k, v in sorted(kinds.items()))
        heads = " | ".join(i.text[:60] for i in items[-3:])
        return f"[compacted {len(items)} items: {counts}] last: {heads}"


class TaskStatus(str, Enum):
    TODO = "todo"
    DOING = "doing"
    DONE = "done"
    BLOCKED = "blocked"


@dataclass(slots=True)
class LedgerTask:
    task_id: str
    title: str
    status: TaskStatus = TaskStatus.TODO
    evidence: str = ""        # how DONE was verified: test id, commit, URL


@dataclass(slots=True)
class ProgressLedger:
    """The durable plan-and-progress record a new context reads first."""

    run_id: str
    goal: str
    tasks: list[LedgerTask] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    version: int = 0

    def add(self, task_id: str, title: str) -> None:
        if any(t.task_id == task_id for t in self.tasks):
            raise ValueError(f"duplicate task {task_id}")
        self.tasks.append(LedgerTask(task_id, title))
        self.version += 1

    def mark(self, task_id: str, status: TaskStatus, evidence: str = "") -> None:
        task = next(t for t in self.tasks if t.task_id == task_id)
        if status is TaskStatus.DONE and not evidence:
            # The single rule that stops premature victory declarations.
            raise ValueError("DONE requires evidence of verification")
        task.status, task.evidence = status, evidence or task.evidence
        self.version += 1

    def next_task(self) -> LedgerTask | None:
        for status in (TaskStatus.DOING, TaskStatus.TODO):
            for task in self.tasks:
                if task.status is status:
                    return task
        return None

    def complete(self) -> bool:
        return bool(self.tasks) and all(t.status is TaskStatus.DONE for t in self.tasks)

    def to_json(self) -> str:
        return json.dumps({
            "run_id": self.run_id, "goal": self.goal, "version": self.version,
            "notes": self.notes,
            "tasks": [{"id": t.task_id, "title": t.title,
                       "status": t.status.value, "evidence": t.evidence}
                      for t in self.tasks],
        }, indent=2)

    @classmethod
    def from_json(cls, raw: str) -> "ProgressLedger":
        data = json.loads(raw)
        ledger = cls(run_id=data["run_id"], goal=data["goal"],
                     notes=list(data.get("notes", [])), version=data["version"])
        ledger.tasks = [LedgerTask(t["id"], t["title"], TaskStatus(t["status"]),
                                   t.get("evidence", "")) for t in data["tasks"]]
        return ledger


class LeaseLost(RuntimeError):
    """Raised when a worker tries to write after its lease moved on."""


class LeaseGuard:
    """Fencing-token lease: one owner per run, stale writers are rejected."""

    def __init__(self, ttl_seconds: float = 60.0,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.ttl = ttl_seconds
        self._clock = clock
        self._owner: str | None = None
        self._fence = 0
        self._expires = 0.0

    def acquire(self, worker_id: str) -> int:
        now = self._clock()
        if self._owner not in (None, worker_id) and now < self._expires:
            raise LeaseLost(f"run held by {self._owner}")
        if self._owner != worker_id:
            self._fence += 1          # every new owner gets a larger token
        self._owner, self._expires = worker_id, now + self.ttl
        return self._fence

    def heartbeat(self, worker_id: str, fence: int) -> None:
        self.check(worker_id, fence)
        self._expires = self._clock() + self.ttl

    def check(self, worker_id: str, fence: int) -> None:
        if worker_id != self._owner or fence != self._fence:
            raise LeaseLost(f"{worker_id} holds stale fence {fence}")
        if self._clock() >= self._expires:
            raise LeaseLost(f"lease for {worker_id} expired")
