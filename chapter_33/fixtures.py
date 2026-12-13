"""In-memory stand-ins for the Postgres tables used by chapter_33/lease.py.

The lease and checkpoint code in the book issues SQL against Postgres. This
fake understands exactly those statements, so the fencing behaviour can be
exercised offline and deterministically. Point LeaseManager and
CheckpointStore at a real psycopg connection wrapper to run against Postgres.
"""

from __future__ import annotations

from contextlib import contextmanager


class InMemoryRunDB:
    def __init__(self) -> None:
        self.leases: dict[str, dict] = {}       # run_id -> {holder, expires_at, token}
        self.fence: dict[str, int] = {}         # run_id -> max_token
        self.checkpoints: list[dict] = []

    def create_run(self, run_id: str) -> None:
        self.leases[run_id] = {"holder": None, "expires_at": 0.0, "token": 0}
        self.fence[run_id] = 0

    @contextmanager
    def transaction(self):
        # Single-threaded fake: statements inside the block already run as one
        # unit. A real implementation opens a database transaction here.
        yield self

    def fetchone(self, sql: str, params: tuple):
        if "UPDATE run_leases" in sql:
            worker_id, expires_at, run_id, now = params
            lease = self.leases[run_id]
            if lease["holder"] is None or lease["expires_at"] < now:
                lease.update(holder=worker_id, expires_at=expires_at,
                             token=lease["token"] + 1)
                return {"token": lease["token"]}
            return None
        if "SELECT max_token FROM run_fence" in sql:
            (run_id,) = params
            return {"max_token": self.fence[run_id]}
        raise NotImplementedError(sql)

    def execute(self, sql: str, params: tuple) -> None:
        if "UPDATE run_fence" in sql:
            token, run_id = params
            self.fence[run_id] = token
        elif "INSERT INTO checkpoints" in sql:
            run_id, step, state, token = params
            self.checkpoints.append(
                {"run_id": run_id, "step": step, "state": state, "token": token})
        else:
            raise NotImplementedError(sql)


def structured_extractor(older, previous):
    """Deterministic extractor for the compaction fixture.

    A production extractor is a model call that returns CompactState fields.
    This one reads tagged lines so tests can check what is carried forward.
    """
    from chapter_33.compaction import CompactState

    out = CompactState()
    for seg in older:
        for line in seg.text.splitlines():
            if line.startswith("DECISION:"):
                out.decisions.append(line[9:].strip())
            elif line.startswith("TODO:"):
                out.open_items.append(line[5:].strip())
            elif line.startswith("FACT:"):
                out.facts.append((line[5:].strip(), seg.kind))
            elif line.startswith("FAILED:"):
                out.failed_approaches.append(line[7:].strip())
    return out
