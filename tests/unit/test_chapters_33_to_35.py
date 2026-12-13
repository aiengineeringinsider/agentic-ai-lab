"""Unit tests for the 2027 edition chapters 33 through 35."""

import pytest

from chapter_33.long_horizon import (CompactionPolicy, ContextItem, LeaseGuard,
                                     LeaseLost, ProgressLedger, TaskStatus)
from chapter_34.agent_identity import (Cart, DelegationToken, ExchangeDenied,
                                       IntentMandate, MandateVerifier,
                                       TokenExchangeService, verify_for_resource)
from chapter_35.skills_registry import (SkillIntegrityError, SkillManifest,
                                        SkillRegistry, ToolDef, ToolSearchIndex, _hash)


class FakeClock:
    def __init__(self, t: float = 1000.0) -> None:
        self.t = t

    def __call__(self) -> float:
        return self.t


# ---------------------------------------------------------------- chapter 33
def test_compaction_keeps_pinned_and_recent():
    items = [ContextItem("goal", "ship the migration", 50, pinned=True)]
    items += [ContextItem("turn", f"step {i}", 1000) for i in range(10)]
    policy = CompactionPolicy(window_tokens=12_000, trigger_ratio=0.7, keep_recent=3)
    assert policy.should_compact(items)
    result = policy.compact(items)
    assert result.items[0].pinned
    assert result.items[1].kind == "summary"
    assert [i.text for i in result.items[-3:]] == ["step 7", "step 8", "step 9"]
    assert result.dropped == 7
    assert result.tokens_after < result.tokens_before


def test_compaction_rejects_unsafe_trigger():
    with pytest.raises(ValueError):
        CompactionPolicy(window_tokens=1000, trigger_ratio=0.99)


def test_ledger_requires_evidence_and_round_trips():
    ledger = ProgressLedger(run_id="r1", goal="port service")
    ledger.add("t1", "write adapter")
    ledger.add("t2", "run integration tests")
    with pytest.raises(ValueError):
        ledger.mark("t1", TaskStatus.DONE)
    ledger.mark("t1", TaskStatus.DONE, evidence="tests/test_adapter.py::ok")
    assert ledger.next_task().task_id == "t2"
    restored = ProgressLedger.from_json(ledger.to_json())
    assert restored.version == ledger.version
    assert not restored.complete()


def test_lease_fences_stale_worker():
    clock = FakeClock()
    lease = LeaseGuard(ttl_seconds=30, clock=clock)
    fence_a = lease.acquire("worker-a")
    with pytest.raises(LeaseLost):
        lease.acquire("worker-b")
    clock.t += 31
    fence_b = lease.acquire("worker-b")
    assert fence_b > fence_a
    with pytest.raises(LeaseLost):
        lease.check("worker-a", fence_a)
    lease.heartbeat("worker-b", fence_b)


# ---------------------------------------------------------------- chapter 34
def _user_token(clock):
    return DelegationToken(subject="user:42", actor="user:42", audience="idp",
                           scopes=frozenset({"calendar.read", "mail.send", "orders.read"}),
                           expires_at=clock() + 3600, parent_jti="root", jti="g1")


def test_exchange_narrows_and_never_widens():
    clock = FakeClock()
    svc = TokenExchangeService({"agent:assistant": frozenset({"calendar.read", "orders.read"})},
                               clock=clock)
    token = svc.exchange(_user_token(clock), "agent:assistant", "calendar-api",
                         {"calendar.read"}, ttl_seconds=10_000)
    assert token.expires_at - clock() <= TokenExchangeService.MAX_TTL_SECONDS
    assert token.actor == "agent:assistant" and token.subject == "user:42"
    verify_for_resource(token, "calendar-api", "calendar.read", now=clock())
    with pytest.raises(PermissionError):
        verify_for_resource(token, "mail-api", "calendar.read", now=clock())
    with pytest.raises(ExchangeDenied):
        svc.exchange(_user_token(clock), "agent:assistant", "mail-api", {"mail.send"})


def test_mandate_caps_spend_and_requires_confirmation():
    clock = FakeClock()
    verifier = MandateVerifier(b"k", clock=clock)
    mandate = verifier.sign(IntentMandate(
        mandate_id="m1", subject="user:42", max_total_cents=10_000, currency="USD",
        allowed_categories=frozenset({"office_supplies"}), expires_at=clock() + 600,
        requires_cart_confirmation_above_cents=5_000))
    small = Cart("shop", "office_supplies", 3_000, "USD")
    big = Cart("shop", "office_supplies", 6_000, "USD")
    assert verifier.authorise(mandate, small).allowed
    assert verifier.authorise(mandate, big).needs_human_confirmation
    verifier.record_settlement(mandate, small)
    verifier.record_settlement(mandate, big)
    assert not verifier.authorise(mandate, Cart("shop", "office_supplies", 2_000, "USD")).allowed
    assert not verifier.authorise(mandate, Cart("shop", "electronics", 10, "USD")).allowed
    tampered = IntentMandate(**{**{n: getattr(mandate, n) for n in mandate.__slots__},
                                "max_total_cents": 10**9})
    assert "signature" in verifier.authorise(tampered, small).reason


# ---------------------------------------------------------------- chapter 35
def test_skill_registry_progressive_disclosure():
    body = "Step 1: read the schema. Step 2: write the migration." * 10
    reg = SkillRegistry(budget_tokens=200)
    reg.register(SkillManifest("db-migration", "Write safe schema migrations", body, _hash(body)))
    assert "db-migration" in reg.metadata_block()
    assert reg.loaded_tokens() == 0
    assert reg.load("db-migration") == body
    assert reg.loaded_tokens() > 0
    reg.register(SkillManifest("tampered", "x", "new body", _hash("old body")))
    with pytest.raises(SkillIntegrityError):
        reg.load("tampered")


def test_tool_search_cuts_context_cost():
    tools = [ToolDef(f"tool_{i}", f"generic operation number {i}", 400) for i in range(50)]
    tools.append(ToolDef("refund_order", "issue a refund for a customer order", 600))
    tools.append(ToolDef("lookup_order", "look up a customer order by id", 500))
    index = ToolSearchIndex(tools, always_loaded={"tool_0"})
    hits = index.search("refund this customer order", k=2)
    assert hits[0].name == "refund_order"
    assert index.context_cost(hits) < index.full_catalogue_cost() / 10
