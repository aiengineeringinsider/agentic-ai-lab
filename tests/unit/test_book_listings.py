"""Tests for code printed in the book that had no test before the 2027 audit."""

import asyncio
import dataclasses
from decimal import Decimal

import pytest

from chapter_03.reasoning_router import PlanStep, _assert_acyclic, _parse_plan
from chapter_07.memory_service import MemoryService
from chapter_09.supervisor import ConflictResolver, WorkerOutcome
from chapter_10.protocols import HardenedMcpClient, SamplingResult, ServerPin
from chapter_27.drills import retry_typed
from chapter_33 import scenarios as ch33
from chapter_33.compaction import Trust
from chapter_34 import scenarios as ch34
from chapter_34.exchange import ExchangeRefused, exchange
from chapter_35 import scenarios as ch35


# ---------------------------------------------------------------- chapter 03
def test_ch03_parse_plan_and_acyclic():
    steps = _parse_plan("1. Find the policy -> search[refund policy]\n"
                        "2. Summarise it -> summarise[#E1]\nsome prose")
    assert [s.tool for s in steps] == ["search", "summarise"]
    assert steps[1].dependencies() == {1}
    _assert_acyclic(steps)
    with pytest.raises(ValueError):
        _assert_acyclic([PlanStep(1, "", "a", "#E2"), PlanStep(2, "", "b", "#E1")])


def test_ch03_token_listing_when_encoding_available():
    tokens = pytest.importorskip("tiktoken")
    try:
        tokens.get_encoding("o200k_base")
    except Exception:
        pytest.skip("tiktoken encoding not downloadable offline")
    from chapter_03.tokens import count_tokens, estimate_cost
    assert count_tokens("The refund was approved.") > 0
    assert estimate_cost("hello", 1000, 1.0, 4.0) > 0


def test_ch03_prompt_listing():
    from chapter_03.prompting import build_messages
    msgs = build_messages("my parcel is late", '{"order_id": "1"}')
    assert msgs[0]["role"] == "system" and "<ticket>" in msgs[1]["content"]


# ---------------------------------------------------------------- chapter 07
def test_ch07_memory_pack_returns_evidence():
    obj = object.__new__(MemoryService)
    obj._count = lambda text: len(text.split())

    @dataclasses.dataclass
    class E:
        text: str
    packed = obj._pack([(0.9, E("a b c")), (0.8, E("d e f"))], max_tokens=100)
    assert len(packed) == 2


# ---------------------------------------------------------------- chapter 09
def _outcome(agent, claim, sources):
    ev = tuple({"topic": "q3_revenue", "claim": claim, "source_id": s} for s in sources)
    return WorkerOutcome(agent, True, f"{agent} says {claim}", ev, 10, 0.01)


def test_ch09_conflict_resolution_policies():
    resolver = ConflictResolver(domain_owner={})
    weighted = resolver.resolve([_outcome("a", "12M", ["s1", "s2", "s3"]),
                                 _outcome("b", "9M", ["s4"])])
    assert weighted.conflicts[0].policy == "evidence_weight"
    tie = resolver.resolve([_outcome("a", "12M", ["s1"]), _outcome("b", "9M", ["s2"])])
    assert tie.conflicts[0].winner is None and "UNRESOLVED" in tie.conclusion
    owned = ConflictResolver({"q3_revenue": "b"}).resolve(
        [_outcome("a", "12M", ["s1", "s2", "s3"]), _outcome("b", "9M", ["s4"])])
    assert owned.conflicts[0].winner == "b"
    assert resolver.resolve([_outcome("a", "12M", ["s1"])]).policy == "no_conflict"


# ---------------------------------------------------------------- chapter 10
def test_ch10_sampling_refused_when_not_pinned():
    client = HardenedMcpClient(transport=None, pin=ServerPin("s", "2025-06-18", "h"), audit=None)
    result = asyncio.run(client.handle_sampling_request(type("R", (), {"max_tokens": 10})()))
    assert isinstance(result, SamplingResult) and not result.ok


# ---------------------------------------------------------------- chapter 27
def test_ch27_retry_deadline_returns_typed_result():
    class R:
        status = "UNAVAILABLE"
        metadata = {}
    result, history = retry_typed(lambda: R(), max_attempts=5, base_delay=10.0,
                                  deadline_seconds=0.001, sleep=lambda s: None)
    assert result.status == "TIMEOUT" and history[-1].status == "DEADLINE"


# ---------------------------------------------------------------- chapters 33-35
def test_ch33_migration_fixture():
    out = ch33.migration_fixture()
    assert out["milestones_completed"] == 10 and out["duplicates"] == 0
    assert out["stale_write_refused"] and out["token_b"] > out["token_a"]


def test_ch33_compaction_trust_only_goes_down():
    out = ch33.compaction_fixture()
    assert out["goal_kept"] and out["summary_trust"] == Trust.UNTRUSTED.name
    assert out["failed_approaches"] == ["codemod v1 broke decorators"]


def test_ch34_delegation_narrows():
    out = ch34.delegation_fixture()
    assert out["hop2_scopes"] == ["flights:search"] and out["lifetime_s"] <= 300


def test_ch34_chaos_suite_refuses_everything():
    audit = ch34.chaos_suite()
    assert audit and all(a["outcome"] == "refused" for a in audit)


def test_ch34_exchange_never_widens():
    with pytest.raises(ExchangeRefused):
        exchange(ch34.user_grant(), "rogue-agent", {"payments:refund"}, "p",
                 ch34.REGISTRY, task_scopes={"payments:refund"})


def test_ch35_skills_progressive_disclosure_and_rug_pull():
    out = ch35.skills_fixture()
    assert not out["unreviewed_loaded"] and out["rug_pull"].startswith("refused")
    assert out["index_chars"] < out["body_chars"] / 10


def test_ch35_tool_search_respects_scopes():
    out = ch35.tool_search_fixture()
    assert out["write_tools_offered"] == [] and "crm_get" in out["loaded"]


def test_ch35_drift_and_poisoning_refused():
    results = {r["case"]: r["outcome"] for r in ch35.drift_fixture()}
    assert results.pop("reviewed server") == "admitted"
    assert set(results.values()) == {"refused"}


# ---------------------------------------------------------------- chapters 11, 25, 28, 29
def test_ch11_reducer_survives_reconnect():
    from chapter_11.agent_console import load_events, replay, replay_with_reconnect
    events = load_events()
    final = replay(events)
    assert final.phase == "done" and final.findings and final.undo_token
    assert replay_with_reconnect(events, drop_after=4) == final


def test_ch11_summary_mode_hides_anomalies():
    from chapter_11.agent_console import review, simulated_changes
    changes = simulated_changes()
    assert review(changes, "summary")["caught"] == 0
    assert review(changes, "full")["catch_rate"] == 1.0


def test_ch25_requirement_change_invalidates_decisions():
    from chapter_25.case_studies import CASES, evaluate, what_changes
    assert evaluate(CASES["claims"])["Verify after every screen action"]
    out = what_changes("support", cost_ceiling_usd=0.50)
    assert "Small model default, escalate on failure" in out["invalidated"]


def test_ch28_transcript_scoring():
    from chapter_28.design_drills import Drill, score_transcript
    weak = score_transcript("I would use an agent framework and a vector database.")
    assert weak["numbers_said"] == 0 and weak["missing_topics"]
    assert Drill("x", started=0).phase(now=9 * 60)[0] == "State and actions"


def test_ch29_story_rubric():
    from chapter_29.story_bank import Story, coverage, score
    s = Story("Hardest debug", "Team of 6.", "x", "y", "p95 fell from 9s to 2s",
              "We added a regression test so it could not recur.")
    assert score(s)["reads_as"] == "ownership"
    assert "Hardest debug" not in coverage([s])["missing_slots"]
