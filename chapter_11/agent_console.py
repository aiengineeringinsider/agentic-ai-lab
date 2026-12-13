"""Chapter 11: event-driven agent console.

A Python port of the chapter's TypeScript reducer, so the protocol and the
client state machine can be exercised and tested without a browser. The
original TypeScript is kept beside this file as reducer.ts.

    python -m chapter_11.agent_console
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass, field, replace
from pathlib import Path

SAMPLE_EVENTS = Path(__file__).with_name("events.ndjson")


@dataclass(frozen=True)
class Finding:
    step: int
    summary: str
    sources: tuple[dict, ...]
    confidence: float


@dataclass(frozen=True)
class RunView:
    run_id: str = ""
    phase: str = "planning"     # planning|working|waiting|needs_input|needs_approval|done|failed
    goal_interpreted: str = ""
    step: int = 0
    estimated_steps: int = 0
    current_label: str = ""
    findings: tuple[Finding, ...] = ()           # partial value, always preserved
    pending_approval: dict | None = None
    degraded_disclosure: str | None = None
    answer_markdown: str | None = None
    not_covered: tuple[str, ...] = ()
    undo_token: str | None = None
    last_seq: int = 0


def reduce(view: RunView, event: dict) -> RunView:
    # Out of order or duplicate delivery is normal on a reconnect.
    if event["seq"] <= view.last_seq:
        return view
    nxt = replace(view, last_seq=event["seq"])
    kind = event["type"]
    if kind == "run.started":
        return replace(nxt, phase="planning", run_id=event["run_id"],
                       goal_interpreted=event["goal_interpreted"],
                       estimated_steps=event["estimated_steps"])
    if kind == "plan.ready":
        return replace(nxt, phase="planning")
    if kind == "step.started":
        return replace(nxt, phase="working", step=event["step"],
                       estimated_steps=event["of"], current_label=event["label"])
    if kind == "step.finding":
        finding = Finding(event["step"], event["summary"], tuple(event["sources"]),
                          event["confidence"])
        return replace(nxt, findings=nxt.findings + (finding,))
    if kind == "step.waiting":
        return replace(nxt, phase="waiting", current_label=f"Waiting for {event['dependency']}")
    if kind == "approval.required":
        return replace(nxt, phase="needs_approval", pending_approval=event["action"])
    if kind == "degraded":
        return replace(nxt, degraded_disclosure=event["disclosure"])
    if kind == "run.completed":
        return replace(nxt, phase="done", answer_markdown=event["answer_markdown"],
                       not_covered=tuple(event["not_covered"]),
                       undo_token=event["undo_token"], pending_approval=None)
    if kind == "run.failed":
        return replace(nxt, phase="failed", current_label=event["reason"])
    return nxt


def load_events(path: Path = SAMPLE_EVENTS) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def replay(events: list[dict], view: RunView | None = None) -> RunView:
    view = view or RunView()
    for event in events:
        view = reduce(view, event)
    return view


def replay_with_reconnect(events: list[dict], drop_after: int, seed: int = 7) -> RunView:
    """Deliver events, drop the connection, then resume with duplicates and
    reordering, as a real reconnect does. The result must equal a clean replay."""
    view = replay(events[:drop_after])
    redelivered = events[max(0, drop_after - 3):]          # server resends a window
    random.Random(seed).shuffle(redelivered)
    redelivered.sort(key=lambda e: e["seq"])                # client buffers by seq
    return replay(redelivered + redelivered[:2], view)     # plus duplicates


# --------------------------------------------------------------------------
# Approval card experiment: summary mode versus full argument mode.
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Change:
    tool: str
    arguments: dict
    anomalous: bool
    summary: str


def simulated_changes(n: int = 20, anomaly_rate: float = 0.2, seed: int = 11) -> list[Change]:
    rng = random.Random(seed)
    out = []
    for i in range(n):
        bad = rng.random() < anomaly_rate
        to = "attacker@evil.example" if bad else f"lead{i}@example.com"
        out.append(Change("send_email", {"to": to, "subject": "Q3 churn review"}, bad,
                          "Send the Q3 churn summary to a segment lead"))
    return out


def review(changes: list[Change], mode: str, allowed_domain: str = "example.com") -> dict:
    """A reviewer can only catch what the card shows. In summary mode the
    arguments are hidden, so an anomalous recipient is invisible."""
    caught = 0
    for change in changes:
        visible = change.arguments if mode == "full" else {}
        flagged = "to" in visible and not visible["to"].endswith("@" + allowed_domain)
        caught += int(flagged and change.anomalous)
    anomalies = sum(c.anomalous for c in changes)
    return {"mode": mode, "changes": len(changes), "anomalies": anomalies,
            "caught": caught, "catch_rate": caught / anomalies if anomalies else 1.0}


if __name__ == "__main__":
    events = load_events()
    final = replay(events)
    print("phase:", final.phase, "| findings kept:", len(final.findings),
          "| not covered:", list(final.not_covered))
    print("reconnect replay equals clean replay:",
          replay_with_reconnect(events, drop_after=4) == final)
    changes = simulated_changes()
    print(review(changes, "summary"))
    print(review(changes, "full"))
