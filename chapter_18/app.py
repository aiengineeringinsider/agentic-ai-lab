"""Streamlit lab for Chapter 18: Human-Agent Collaboration and Governance."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=18,
    title='Human-Agent Collaboration and Governance',
    modules=['chapter_18/governance.py'],
    exercise="Route a day of synthetic escalations through `EscalationRouter` to size the review queue, then expire an agent's authority in its `AgentRecord` and confirm that `may_call` refuses it.",
    demo=None,
)
