"""Streamlit lab for Chapter 34: Agent Identity, Delegated Authorisation, and Agentic Commerce."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=34,
    title='Agent Identity, Delegated Authorisation, and Agentic Commerce',
    modules=['chapter_34/exchange.py', 'chapter_34/mandates.py', 'chapter_34/scenarios.py'],
    exercise='Run \\code{python -m chapter\\_34.scenarios} to execute the delegation and commerce fixtures and the chaos suite. Confirm that every widening, over-deep delegation, expired token, replay, over-limit cart, foreign merchant, currency switch, and tampered mandate is refused, and that each refusal is audited with its reason. Then add an attack of your own.',
    demo='chapter_34.scenarios',
)
