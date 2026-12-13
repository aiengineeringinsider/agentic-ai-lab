"""Offline stand-ins for the collaborators that chapter_34 code expects."""

from __future__ import annotations

import hashlib
import hmac
import json


class AgentRegistry:
    """Each agent's own approved scopes, set at agent review time."""

    def __init__(self, approved: dict[str, set[str]]) -> None:
        self._approved = {k: frozenset(v) for k, v in approved.items()}

    def approved_scopes(self, actor: str) -> frozenset[str]:
        return self._approved.get(actor, frozenset())


class HmacKeys:
    """Per-user signing keys. Production uses asymmetric keys held on the
    user's device; HMAC keeps the fixture dependency free."""

    def __init__(self) -> None:
        self._keys: dict[str, bytes] = {}

    def enroll(self, user: str, secret: bytes) -> None:
        self._keys[user] = secret

    @staticmethod
    def _payload(intent) -> bytes:
        return json.dumps({
            "mandate_id": intent.mandate_id, "user": intent.user,
            "max_total": str(intent.max_total), "currency": intent.currency,
            "merchants": sorted(intent.merchants), "expires_at": intent.expires_at,
        }, sort_keys=True).encode()

    def sign(self, user: str, intent) -> bytes:
        return hmac.new(self._keys[user], self._payload(intent), hashlib.sha256).digest()

    def verify(self, user: str, signature: bytes, intent) -> bool:
        key = self._keys.get(user)
        if key is None:
            return False
        expected = hmac.new(key, self._payload(intent), hashlib.sha256).digest()
        return hmac.compare_digest(expected, signature)


class NonceSet:
    """Single-use nonces. Production backs this with a unique index."""

    def __init__(self) -> None:
        self._seen: set[str] = set()

    def add_if_absent(self, nonce: str) -> bool:
        if nonce in self._seen:
            return False
        self._seen.add(nonce)
        return True
