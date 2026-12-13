"""Chapter 33 lab: the migration fixture.

    python -m chapter_33.scenarios

Runs a ten-milestone migration with two workers. Worker A pauses mid-run (a
long GC pause or a network partition), its lease expires, worker B takes over,
and then A wakes up and tries to write. The run must finish every milestone
exactly once and must refuse A's stale write. A second scenario compacts a
long transcript and shows that trust only ever goes down.
"""

from __future__ import annotations

import json
import time

from chapter_33.compaction import CompactState, Compactor, Segment, Trust
from chapter_33.fixtures import InMemoryRunDB, structured_extractor
from chapter_33.lease import CheckpointStore, LeaseManager, StaleTokenError

MILESTONES = [f"migrate module {i}" for i in range(1, 11)]


def migration_fixture(pause_at: int = 4) -> dict:
    db = InMemoryRunDB()
    db.create_run("run_7f3a")
    leases, store = LeaseManager(db, ttl_s=30.0), CheckpointStore(db)

    token_a = leases.acquire("run_7f3a", "worker-a")
    done: list[str] = []
    for step, milestone in enumerate(MILESTONES[:pause_at], start=1):
        store.write("run_7f3a", step, milestone.encode(), token_a)
        done.append(milestone)

    # Worker A stalls. Simulate the lease expiring by moving its expiry back.
    db.leases["run_7f3a"]["expires_at"] = time.time() - 1
    token_b = leases.acquire("run_7f3a", "worker-b")
    assert token_b is not None and token_b > token_a

    # B resumes from the ledger, not from its own memory of the run.
    resume_from = len(db.checkpoints)
    for step, milestone in enumerate(MILESTONES[resume_from:], start=resume_from + 1):
        store.write("run_7f3a", step, milestone.encode(), token_b)
        done.append(milestone)

    # A wakes up and tries to commit the milestone it was working on.
    stale_refused = False
    try:
        store.write("run_7f3a", pause_at + 1, MILESTONES[pause_at].encode(), token_a)
    except StaleTokenError:
        stale_refused = True

    return {
        "milestones_completed": len(done),
        "duplicates": len(done) - len(set(done)),
        "token_a": token_a,
        "token_b": token_b,
        "stale_write_refused": stale_refused,
        "checkpoints_written": len(db.checkpoints),
    }


def compaction_fixture() -> dict:
    segments = [Segment("Goal: migrate billing to the async client", 40, Trust.OPERATOR, "goal")]
    for i in range(12):
        trust = Trust.UNTRUSTED if i == 3 else Trust.INTERNAL
        text = f"FACT: module {i} has {i * 3} call sites\nTODO: migrate module {i + 1}"
        if i == 2:
            text += "\nFAILED: codemod v1 broke decorators"
        segments.append(Segment(text, 400, trust, "tool_result"))
    kept, state = Compactor(structured_extractor, budget_tokens=4_000).compact(
        segments, CompactState())
    return {
        "segments_before": len(segments),
        "segments_after": len(kept),
        "goal_kept": kept[0].kind == "goal",
        "facts_carried": len(state.facts),
        "failed_approaches": state.failed_approaches,
        "summary_trust": state.trust.name,
    }


if __name__ == "__main__":
    print(json.dumps({"migration": migration_fixture(),
                      "compaction": compaction_fixture()}, indent=2))
