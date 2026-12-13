"""Chapter 28: timed system design drills.

The forty-five minute script as data, a drill clock that tells you which
phase you should be in, and a transcript scorer that counts what the levelling
rubric listens for: numbers said aloud and trade-offs stated as choices.

Record yourself with any voice recorder, transcribe it (most phones do this),
and score the transcript:

    python -m chapter_28.design_drills transcript.txt
"""

from __future__ import annotations

import re
import sys
import time
from dataclasses import dataclass, field

SCRIPT = [  # (start_min, end_min, phase, what to produce)
    (0, 8, "Requirements", "the eight numbers, the oracle, the scope cut"),
    (8, 12, "State and actions", "state schema and action space"),
    (12, 20, "Architecture", "control pattern, draw the architecture"),
    (20, 28, "Failure and safety", "failure ladder, safety, human gates"),
    (28, 35, "Scale and cost", "scale, cost arithmetic, capacity"),
    (35, 41, "Measurement and rollout", "evaluation, canary, rollback"),
    (41, 45, "Your questions", "questions that show scope of influence"),
]

PROMPTS = [
    "Design a deep research agent at consumer scale.",
    "Design an incident response agent for an SRE team.",
    "Design a customer support agent that can issue refunds.",
    "Design a coding agent that opens pull requests on a monorepo.",
    "Design a computer-use agent that enters insurance claims into a legacy desktop app.",
    "Design an agent that books travel and pays within a user's budget.",
]

TRADEOFF_MARKERS = re.compile(
    r"\b(instead of|rather than|at the cost of|trade-?off|versus|vs\.?|we give up|"
    r"the alternative|i rejected|i chose|because)\b", re.I)
NUMBER = re.compile(r"(?<![\w.])(\$?\d[\d,]*(?:\.\d+)?\s?(?:%|ms|s|k|m|x|tokens|per)?)", re.I)
REQUIRED_TOPICS = {
    "requirements": r"\b(p95|latency|throughput|per day|qps|rps)\b",
    "oracle": r"\b(oracle|success criteri|definition of done|grounded)\b",
    "failure": r"\b(degrad|fallback|timeout|circuit|retry)\b",
    "safety": r"\b(approval|human|injection|least privilege|sandbox)\b",
    "cost": r"\b(cost|\$|tokens|cache)\b",
    "measurement": r"\b(eval|metric|canary|rollback|a/b|regression)\b",
}


@dataclass
class Drill:
    prompt: str
    started: float = field(default_factory=time.monotonic)

    def phase(self, now: float | None = None) -> tuple[str, str, float]:
        minutes = ((now or time.monotonic()) - self.started) / 60
        for start, end, name, produce in SCRIPT:
            if minutes < end:
                return name, produce, end - minutes
        return "Over time", "wrap up now", 0.0


def score_transcript(text: str) -> dict:
    numbers = NUMBER.findall(text)
    tradeoffs = TRADEOFF_MARKERS.findall(text)
    covered = {k: bool(re.search(p, text, re.I)) for k, p in REQUIRED_TOPICS.items()}
    signals = len(numbers) >= 8, len(tradeoffs) >= 4, all(covered.values())
    level = "senior" if all(signals) else ("mid" if any(signals) else "below mid")
    return {
        "numbers_said": len(numbers),
        "tradeoffs_named": len(tradeoffs),
        "topics_covered": covered,
        "missing_topics": [k for k, v in covered.items() if not v],
        "rough_level_signal": level,
    }


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(score_transcript(open(sys.argv[1], encoding="utf-8").read()))
    else:
        for start, end, name, produce in SCRIPT:
            print(f"{start:>2}-{end:<2} min  {name:<24} {produce}")
