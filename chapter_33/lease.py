"""chapter_33/lease.py"""

from __future__ import annotations

import time


class StaleTokenError(Exception):
    pass


class LeaseManager:
    def __init__(self, db, ttl_s: float = 30.0) -> None:
        self._db = db
        self._ttl = ttl_s

    def acquire(self, run_id: str, worker_id: str) -> int | None:
        now = time.time()
        # One statement: take the lease only if it is free or expired, and bump
        # the token. The token never decreases, even across lease holders.
        row = self._db.fetchone(
            """
            UPDATE run_leases
               SET holder = %s, expires_at = %s, token = token + 1
             WHERE run_id = %s AND (holder IS NULL OR expires_at < %s)
         RETURNING token
            """,
            (worker_id, now + self._ttl, run_id, now),
        )
        return row["token"] if row else None


class CheckpointStore:
    def __init__(self, db) -> None:
        self._db = db

    def write(self, run_id: str, step: int, state: bytes, token: int) -> None:
        with self._db.transaction():
            # The comparison and the write happen together, so a stale worker
            # cannot slip a write in between a check and an update.
            seen = self._db.fetchone(
                "SELECT max_token FROM run_fence WHERE run_id = %s FOR UPDATE",
                (run_id,),
            )["max_token"]
            if token < seen:
                raise StaleTokenError(f"token {token} below fence {seen}")
            self._db.execute(
                "UPDATE run_fence SET max_token = %s WHERE run_id = %s",
                (token, run_id),
            )
            self._db.execute(
                "INSERT INTO checkpoints (run_id, step, state, token) VALUES (%s, %s, %s, %s)",
                (run_id, step, state, token),
            )
