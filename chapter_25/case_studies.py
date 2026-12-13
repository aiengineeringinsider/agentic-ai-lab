"""Chapter 25: the three case studies as requirement-driven decision checks.

Each case study states its requirements as numbers (Tables 25.1 to 25.3). Each
architectural decision in the chapter is encoded with the condition that
justifies it. Change one requirement and the lab reports which decisions no
longer follow from the numbers, and which new ones now do.

    python -m chapter_25.case_studies
    python -m chapter_25.case_studies support cost_ceiling_usd=0.50
"""

from __future__ import annotations

import sys
from dataclasses import asdict, dataclass, replace
from typing import Callable


@dataclass(frozen=True)
class Requirements:
    runs_per_day: int
    p95_latency_s: float
    max_steps: int
    accuracy_target: float
    cost_ceiling_usd: float
    writes: str                 # "none", "gated", "auto"
    gated_share: float          # share of runs that would hit an approval gate
    data_class: str             # "confidential", "personal", "health"
    interactive: bool


CASES: dict[str, Requirements] = {
    "research": Requirements(4_000, 60, 12, 0.90, 0.35, "none", 0.0, "confidential", True),
    "support": Requirements(60_000, 20, 6, 0.45, 0.06, "gated", 0.03, "personal", True),
    "claims": Requirements(2_000, 8 * 3600, 30, 0.99, 0.40, "auto", 0.0, "health", False),
}

PER_STEP_SUCCESS = 0.95          # unverified per-action success (Chapter 19)
REVIEW_SECONDS = 40              # median real review time after reclassification
REVIEWER_SECONDS_PER_DAY = 6 * 3600


def _end_to_end(r: Requirements) -> float:
    return PER_STEP_SUCCESS ** r.max_steps


def _reviewers(r: Requirements) -> float:
    return r.runs_per_day * r.gated_share * REVIEW_SECONDS / REVIEWER_SECONDS_PER_DAY


@dataclass(frozen=True)
class Decision:
    name: str
    holds: Callable[[Requirements], bool]
    because: Callable[[Requirements], str]


DECISIONS: list[Decision] = [
    Decision("Queue intake instead of serving synchronously",
             lambda r: r.runs_per_day >= 1_000 or not r.interactive,
             lambda r: f"{r.runs_per_day:,} runs/day, interactive={r.interactive}"),
    Decision("Stream progress events (first signal fast)",
             lambda r: r.interactive and r.p95_latency_s > 10,
             lambda r: f"p95 budget {r.p95_latency_s:g}s is too long to wait silently"),
    Decision("Sub-agent isolation with an evidence ledger",
             lambda r: r.max_steps >= 8 and r.writes == "none",
             lambda r: f"up to {r.max_steps} research steps would bloat one context"),
    Decision("Grade evidence before synthesis, with a refusal path",
             lambda r: r.accuracy_target >= 0.85 and r.writes == "none",
             lambda r: f"accuracy target {r.accuracy_target:.0%} of fully supported answers"),
    Decision("Router in front of deterministic workflows",
             lambda r: r.max_steps <= 6 and r.runs_per_day >= 20_000,
             lambda r: f"short horizon ({r.max_steps}) at {r.runs_per_day:,}/day"),
    Decision("Small model default, escalate on failure",
             lambda r: r.cost_ceiling_usd <= 0.10,
             lambda r: f"cost ceiling ${r.cost_ceiling_usd:.2f} per run"),
    Decision("Plan approval capacity before placing gates",
             lambda r: r.writes == "gated" and _reviewers(r) >= 1,
             lambda r: f"needs about {_reviewers(r):.1f} full-time reviewers"),
    Decision("No approval gates at all",
             lambda r: r.writes == "none",
             lambda r: "read-only scope"),
    Decision("Verify after every screen action",
             lambda r: r.max_steps >= 15 and _end_to_end(r) < r.accuracy_target,
             lambda r: f"unverified end-to-end success {_end_to_end(r):.0%} < target {r.accuracy_target:.0%}"),
    Decision("Trajectory replay to cut vision calls",
             lambda r: r.max_steps >= 20 and r.cost_ceiling_usd < 1.0,
             lambda r: f"{r.max_steps} actions under ${r.cost_ceiling_usd:.2f}"),
    Decision("On-premises or regional processing",
             lambda r: r.data_class in {"personal", "health"},
             lambda r: f"data class: {r.data_class}"),
]


def evaluate(req: Requirements) -> dict[str, str | None]:
    """Decision name -> reason if it holds, None if it does not."""
    return {d.name: (d.because(req) if d.holds(req) else None) for d in DECISIONS}


def what_changes(case: str, **overrides) -> dict:
    base = CASES[case]
    changed = replace(base, **overrides)
    before, after = evaluate(base), evaluate(changed)
    return {
        "case": case,
        "overrides": overrides,
        "invalidated": [n for n in before if before[n] and not after[n]],
        "newly_required": [n for n in after if after[n] and not before[n]],
        "still_hold": [n for n in after if after[n] and before[n]],
    }


def _parse(value: str, current):
    if isinstance(current, bool):
        return value.lower() in {"1", "true", "yes"}
    return type(current)(value)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        for name, req in CASES.items():
            print(f"\n== {name} ==")
            for decision, why in evaluate(req).items():
                if why:
                    print(f"  + {decision}: {why}")
    else:
        case, *pairs = sys.argv[1:]
        base = asdict(CASES[case])
        overrides = {k: _parse(v, base[k]) for k, v in (p.split("=", 1) for p in pairs)}
        for key, value in what_changes(case, **overrides).items():
            print(f"{key}: {value}")
