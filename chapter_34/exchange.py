"""chapter_34/exchange.py

Implements the narrowing policy for an RFC 8693 style token exchange. The
authorisation server calls this after verifying the presented token.
"""

from __future__ import annotations

from dataclasses import dataclass
import time


class ExchangeRefused(Exception):
    pass


@dataclass(frozen=True, slots=True)
class Grant:
    subject: str                    # the user the action is for
    actor_chain: tuple[str, ...]    # outermost first: agent, sub-agent, ...
    scopes: frozenset[str]
    audience: str
    expires_at: float


MAX_DEPTH = 3                       # user -> agent -> sub-agent -> tool


def exchange(presented: Grant, actor: str, requested_scopes: set[str],
             audience: str, agent_registry, task_scopes: set[str]) -> Grant:
    if len(presented.actor_chain) >= MAX_DEPTH:
        raise ExchangeRefused("delegation chain too deep")

    approved = agent_registry.approved_scopes(actor)       # the agent's own set
    # The intersection rule, applied at every hop. Nothing outside the
    # presented token can be added, whatever the caller asks for.
    granted = presented.scopes & approved & frozenset(task_scopes) & frozenset(requested_scopes)
    if not granted:
        raise ExchangeRefused("no scope survives the intersection")

    lifetime = min(presented.expires_at - time.time(), 300.0)
    if lifetime <= 0:
        raise ExchangeRefused("presented token expired")

    return Grant(
        subject=presented.subject,
        actor_chain=presented.actor_chain + (actor,),
        scopes=granted,
        audience=audience,                    # one audience per token
        expires_at=time.time() + lifetime,
    )
