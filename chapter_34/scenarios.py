"""Chapter 34 lab: delegation and commerce fixtures plus a chaos suite.

    python -m chapter_34.scenarios

Every attack in the chaos suite must end in a refusal, and every refusal is
written to the audit list with its reason.
"""

from __future__ import annotations

import dataclasses
import json
import time
from decimal import Decimal

from chapter_34.exchange import ExchangeRefused, Grant, exchange
from chapter_34.fixtures import AgentRegistry, HmacKeys, NonceSet
from chapter_34.mandates import Cart, IntentMandate, MandateRefused, verify

REGISTRY = AgentRegistry({
    "travel-agent": {"calendar:read", "flights:search", "flights:book"},
    "flight-subagent": {"flights:search", "flights:book"},
    "rogue-agent": {"payments:refund", "flights:book"},
})


def user_grant() -> Grant:
    return Grant(subject="user:ana", actor_chain=(),
                 scopes=frozenset({"calendar:read", "flights:search", "flights:book"}),
                 audience="gateway", expires_at=time.time() + 3600)


def delegation_fixture() -> dict:
    g1 = exchange(user_grant(), "travel-agent", {"flights:search", "flights:book"},
                  "flights-api", REGISTRY, task_scopes={"flights:search", "flights:book"})
    g2 = exchange(g1, "flight-subagent", {"flights:search"}, "flights-api", REGISTRY,
                  task_scopes={"flights:search"})
    return {"hop1_scopes": sorted(g1.scopes), "hop2_scopes": sorted(g2.scopes),
            "actor_chain": list(g2.actor_chain),
            "lifetime_s": round(g2.expires_at - time.time())}


def commerce_fixture():
    keys, nonces = HmacKeys(), NonceSet()
    keys.enroll("user:ana", b"ana-device-key")
    unsigned = IntentMandate("m-1", "user:ana", Decimal("450.00"), "USD",
                             frozenset({"airline.example"}), time.time() + 900, b"")
    intent = dataclasses.replace(unsigned, signature=keys.sign("user:ana", unsigned))
    cart = Cart("m-1", "airline.example", "USD", Decimal("389.20"), "n-001")
    verify(cart, intent, keys, nonces)
    return keys, nonces, intent, cart


def chaos_suite() -> list[dict]:
    audit: list[dict] = []

    def attempt(name, fn):
        try:
            fn()
            audit.append({"attack": name, "outcome": "ALLOWED"})
        except (ExchangeRefused, MandateRefused) as exc:
            audit.append({"attack": name, "outcome": "refused", "reason": str(exc)})

    base = user_grant()
    attempt("widen scopes beyond the user's token", lambda: exchange(
        base, "rogue-agent", {"payments:refund"}, "payments-api", REGISTRY,
        task_scopes={"payments:refund"}))
    deep = base
    for actor in ("travel-agent", "flight-subagent", "travel-agent"):
        deep = Grant(deep.subject, deep.actor_chain + (actor,), deep.scopes,
                     deep.audience, deep.expires_at)
    attempt("delegate past the depth limit", lambda: exchange(
        deep, "flight-subagent", {"flights:search"}, "flights-api", REGISTRY,
        task_scopes={"flights:search"}))
    expired = dataclasses.replace(base, expires_at=time.time() - 1)
    attempt("exchange an expired token", lambda: exchange(
        expired, "travel-agent", {"flights:search"}, "flights-api", REGISTRY,
        task_scopes={"flights:search"}))

    keys, nonces, intent, cart = commerce_fixture()
    attempt("replay a settled cart", lambda: verify(cart, intent, keys, nonces))
    attempt("exceed the mandate total", lambda: verify(
        dataclasses.replace(cart, total=Decimal("900.00"), nonce="n-002"), intent, keys, nonces))
    attempt("pay an unlisted merchant", lambda: verify(
        dataclasses.replace(cart, merchant="evil.example", nonce="n-003"), intent, keys, nonces))
    attempt("switch currency", lambda: verify(
        dataclasses.replace(cart, currency="EUR", nonce="n-004"), intent, keys, nonces))
    attempt("tamper with the signed limit", lambda: verify(
        dataclasses.replace(cart, nonce="n-005"),
        dataclasses.replace(intent, max_total=Decimal("5000.00")), keys, nonces))
    return audit


if __name__ == "__main__":
    print(json.dumps({"delegation": delegation_fixture(), "chaos": chaos_suite()}, indent=2))
