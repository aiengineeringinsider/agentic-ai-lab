from __future__ import annotations

"""Agent identity, delegated authorisation, and purchase mandates (Chapter 34,
2027 edition).

The model never holds a long-lived credential. A user grants an agent a
narrow, short-lived, audience-bound token through token exchange, and every
spend is checked against a signed mandate that the user, not the model,
approved.
"""

import hashlib
import hmac
import json
import time
from dataclasses import dataclass, field
from typing import Callable


@dataclass(frozen=True, slots=True)
class DelegationToken:
    subject: str              # the human on whose behalf the agent acts
    actor: str                # the agent workload identity (the "act" claim)
    audience: str             # the one resource server that may accept it
    scopes: frozenset[str]
    expires_at: float
    parent_jti: str           # links the token to the grant it came from
    jti: str


class ExchangeDenied(PermissionError):
    pass


class TokenExchangeService:
    """RFC 8693 style exchange that can only narrow, never widen, authority."""

    MAX_TTL_SECONDS = 900

    def __init__(self, agent_registry: dict[str, frozenset[str]],
                 clock: Callable[[], float] = time.time) -> None:
        # agent_id -> the scope ceiling that agent may ever be granted
        self._registry = agent_registry
        self._clock = clock
        self._counter = 0

    def exchange(self, subject_token: DelegationToken, agent_id: str,
                 audience: str, requested: set[str],
                 ttl_seconds: int = 300) -> DelegationToken:
        now = self._clock()
        if subject_token.expires_at <= now:
            raise ExchangeDenied("subject token expired")
        if agent_id not in self._registry:
            raise ExchangeDenied(f"unregistered agent {agent_id}")

        ceiling = self._registry[agent_id] & subject_token.scopes
        widened = set(requested) - ceiling
        if widened:
            # Never silently trim: the caller must learn what it cannot have.
            raise ExchangeDenied(f"scopes exceed delegation: {sorted(widened)}")

        ttl = min(ttl_seconds, self.MAX_TTL_SECONDS)
        expires = min(now + ttl, subject_token.expires_at)
        self._counter += 1
        return DelegationToken(
            subject=subject_token.subject, actor=agent_id, audience=audience,
            scopes=frozenset(requested), expires_at=expires,
            parent_jti=subject_token.jti, jti=f"{subject_token.jti}.{self._counter}",
        )


def verify_for_resource(token: DelegationToken, audience: str, scope: str,
                        now: float | None = None) -> None:
    """What a resource server checks on every request, in this order."""
    now = time.time() if now is None else now
    if token.audience != audience:
        raise PermissionError("token minted for a different resource")
    if token.expires_at <= now:
        raise PermissionError("token expired")
    if scope not in token.scopes:
        raise PermissionError(f"missing scope {scope}")


@dataclass(frozen=True, slots=True)
class IntentMandate:
    """A user-approved, signed statement of what the agent may buy."""

    mandate_id: str
    subject: str
    max_total_cents: int
    currency: str
    allowed_categories: frozenset[str]
    expires_at: float
    requires_cart_confirmation_above_cents: int
    signature: str = ""

    def payload(self) -> bytes:
        body = {
            "id": self.mandate_id, "sub": self.subject,
            "max": self.max_total_cents, "cur": self.currency,
            "cats": sorted(self.allowed_categories), "exp": self.expires_at,
            "confirm_above": self.requires_cart_confirmation_above_cents,
        }
        return json.dumps(body, sort_keys=True).encode()


@dataclass(frozen=True, slots=True)
class Cart:
    merchant: str
    category: str
    total_cents: int
    currency: str
    line_items: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True, slots=True)
class MandateDecision:
    allowed: bool
    needs_human_confirmation: bool
    reason: str


class MandateVerifier:
    """Checks a cart against a mandate. The model's reasoning is not an input."""

    def __init__(self, signing_key: bytes,
                 clock: Callable[[], float] = time.time) -> None:
        self._key = signing_key
        self._clock = clock
        self._spent: dict[str, int] = {}

    def sign(self, mandate: IntentMandate) -> IntentMandate:
        sig = hmac.new(self._key, mandate.payload(), hashlib.sha256).hexdigest()
        return IntentMandate(**{**_fields(mandate), "signature": sig})

    def authorise(self, mandate: IntentMandate, cart: Cart) -> MandateDecision:
        expected = hmac.new(self._key, mandate.payload(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, mandate.signature):
            return MandateDecision(False, False, "mandate signature invalid")
        if self._clock() >= mandate.expires_at:
            return MandateDecision(False, False, "mandate expired")
        if cart.currency != mandate.currency:
            return MandateDecision(False, False, "currency mismatch")
        if cart.category not in mandate.allowed_categories:
            return MandateDecision(False, False, f"category {cart.category} not allowed")

        spent = self._spent.get(mandate.mandate_id, 0)
        if spent + cart.total_cents > mandate.max_total_cents:
            return MandateDecision(False, False, "mandate budget exhausted")

        confirm = cart.total_cents > mandate.requires_cart_confirmation_above_cents
        return MandateDecision(True, confirm,
                               "human must confirm cart" if confirm else "within mandate")

    def record_settlement(self, mandate: IntentMandate, cart: Cart) -> None:
        """Call only after the payment network confirms, never before."""
        self._spent[mandate.mandate_id] = (
            self._spent.get(mandate.mandate_id, 0) + cart.total_cents)


def _fields(mandate: IntentMandate) -> dict:
    return {name: getattr(mandate, name) for name in mandate.__slots__}
