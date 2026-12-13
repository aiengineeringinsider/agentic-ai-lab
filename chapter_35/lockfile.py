"""chapter_35/lockfile.py: enforce capabilities.lock.json before anything loads.

Not printed in the book as code; it implements the "policy" block of the
lockfile listing. A server is admitted only if its artifact and its tool
descriptions hash to the pinned values, and only with the approved scopes.
"""

from __future__ import annotations

import json
from hashlib import sha256
from pathlib import Path


class CapabilityRefused(Exception):
    pass


def descriptions_hash(tools: list[dict]) -> str:
    canonical = "\n".join(f"{t['name']}\x1f{t['description']}"
                          for t in sorted(tools, key=lambda t: t["name"]))
    return sha256(canonical.encode()).hexdigest()


class Lockfile:
    def __init__(self, data: dict) -> None:
        self.data = data

    @classmethod
    def load(cls, path: Path) -> "Lockfile":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    def admit_server(self, name: str, artifact_sha256: str, tools: list[dict],
                     requested_scopes: set[str]) -> frozenset[str]:
        pin = self.data["servers"].get(name)
        policy = self.data["policy"]
        if pin is None:
            # The book's policy is "refuse"; nothing unpinned is ever admitted.
            raise CapabilityRefused(f"{name} is not pinned (policy: {policy['unpinned']})")
        if artifact_sha256 != pin["artifact_sha256"]:
            raise CapabilityRefused(f"{name} artifact differs from the reviewed build")
        if descriptions_hash(tools) != pin["tool_descriptions_sha256"]:
            # disable_and_alert: the server is refused before any description
            # reaches a model context.
            raise CapabilityRefused(f"{name} tool descriptions drifted since review")
        extra = set(requested_scopes) - set(pin["approved_scopes"])
        if extra and policy["new_scope_request"] == "require_review":
            raise CapabilityRefused(f"{name} requests unreviewed scopes {sorted(extra)}")
        return frozenset(requested_scopes)
