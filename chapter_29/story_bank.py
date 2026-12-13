"""Chapter 29: the twelve-story bank and the two-criteria rubric.

Every story needs one number a skeptical listener could check and one systemic
change. This module stores stories in the chapter's five-part structure,
scores them, and shows which questions each story can lead.

    python -m chapter_29.story_bank stories.json
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict, dataclass

SLOTS = {  # story -> what it must contain (Table 29.1)
    "Hardest debug": "the false hypothesis you held and how you falsified it",
    "Your worst failure": "your specific error, the cost, the systemic change",
    "Shipped despite risk": "the risk you accepted, the bound you put on it, who agreed",
    "Refused to ship": "what you would not accept and what it cost you",
    "Changed your mind": "the evidence that moved you and how quickly",
    "Disagreed with a leader": "the argument, the outcome, how you behaved after losing",
    "Ambiguous problem": "how you converted vagueness into a testable question",
    "Cross-functional win": "the translation you performed between two groups",
    "Mentored someone": "what changed in their work, not just that you helped",
    "Cost or efficiency win": "before and after unit economics",
    "Ethical concern raised": "what you noticed, to whom you raised it, the result",
    "Handled a live incident": "the timeline, the decision you made under pressure",
}

QUESTION_MATRIX = {  # Figure 29.1
    "Tell me about a failure": ["Your worst failure", "Changed your mind"],
    "Tell me about a conflict": ["Disagreed with a leader", "Refused to ship"],
    "Time you were wrong": ["Changed your mind", "Your worst failure"],
    "Ethical concern": ["Refused to ship", "Disagreed with a leader"],
    "Ambiguous project": ["Ambiguous problem", "Hardest debug"],
    "Hardest technical problem": ["Hardest debug", "Ambiguous problem"],
}

NUMBER = re.compile(r"\d")
MECHANISM = re.compile(r"\b(because|which meant|so that|caused|the mechanism|due to)\b", re.I)
SYSTEMIC = re.compile(r"\b(so it could not|added a (test|check|gate|alert)|runbook|policy|"
                      r"now (every|all)|automated|regression test|process)\b", re.I)


@dataclass
class Story:
    slot: str
    situation: str
    problem: str
    insight: str
    numbers: str
    effect: str

    def text(self) -> str:
        return " ".join([self.situation, self.problem, self.insight, self.numbers, self.effect])


def score(story: Story) -> dict:
    text = story.text()
    has_number = bool(NUMBER.search(story.numbers or text))
    has_systemic = bool(SYSTEMIC.search(story.effect))
    mechanisms = len(MECHANISM.findall(text))
    verdict = ("ownership" if has_number and has_systemic else
               "firefighting" if has_number else
               "unsubstantiated" if has_systemic else "anecdote")
    return {"slot": story.slot, "has_checkable_number": has_number,
            "has_systemic_change": has_systemic, "mechanisms": mechanisms,
            "reads_as": verdict, "must_contain": SLOTS.get(story.slot, "")}


def coverage(stories: list[Story]) -> dict:
    have = {s.slot for s in stories}
    return {"missing_slots": [s for s in SLOTS if s not in have],
            "questions_without_a_lead": [q for q, leads in QUESTION_MATRIX.items()
                                         if not any(l in have for l in leads)]}


def load(path: str) -> list[Story]:
    return [Story(**row) for row in json.loads(open(path, encoding="utf-8").read())]


if __name__ == "__main__":
    stories = load(sys.argv[1]) if len(sys.argv) > 1 else [Story(
        "Your worst failure",
        "I owned retrieval for a 40-person analyst team.",
        "During a partial index outage retrieval returned empty sets, and the agent "
        "treated empty as a valid answer because the tool had no typed EMPTY result.",
        "Empty and unavailable are different outcomes and must be typed differently.",
        "Ungrounded answers went from 7% to 0.4% after the fix.",
        "I added a typed EMPTY status and a regression test so it could not recur.")]
    for s in stories:
        print(json.dumps(score(s)))
    print(json.dumps(coverage(stories)))
