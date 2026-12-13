"""chapter_34/mandates.py"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
import time


class MandateRefused(Exception):
    pass


@dataclass(frozen=True, slots=True)
class IntentMandate:
    mandate_id: str
    user: str
    max_total: Decimal
    currency: str
    merchants: frozenset[str]
    expires_at: float
    signature: bytes


@dataclass(frozen=True, slots=True)
class Cart:
    intent_id: str
    merchant: str
    currency: str
    total: Decimal
    nonce: str


def verify(cart: Cart, intent: IntentMandate, keys, spent_nonces) -> None:
    if not keys.verify(intent.user, intent.signature, intent):
        raise MandateRefused("intent signature invalid")
    if cart.intent_id != intent.mandate_id:
        raise MandateRefused("cart does not reference this intent")
    if time.time() > intent.expires_at:
        raise MandateRefused("intent expired")
    if cart.merchant not in intent.merchants:
        raise MandateRefused("merchant outside mandate")
    if cart.currency != intent.currency:
        raise MandateRefused("currency differs from mandate")   # never convert silently
    if cart.total > intent.max_total:
        raise MandateRefused("total exceeds mandate; user step-up required")
    if not spent_nonces.add_if_absent(cart.nonce):
        raise MandateRefused("nonce already used; possible replay")
