"""Streamlit lab for Chapter 01: Introduction to Agentic AI."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=1,
    title='Introduction to Agentic AI',
    modules=['chapter_01/bounded_loop.py'],
    exercise='Write a scripted `ReasoningModel` stub and drive `BoundedAgentLoop` into each `StopReason` in turn: answered, step limit, token limit, deadline, and no progress. Compare the `RunResult` each run returns.',
    demo=None,
)
