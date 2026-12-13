"""Streamlit lab for Chapter 11: User Experience Design for Agentic Systems."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=11,
    title='User Experience Design for Agentic Systems',
    modules=['chapter_11/agent_console.py', 'chapter_11/reducer.ts'],
    exercise='Run `python -m chapter_11.agent_console` to replay the event stream, drop and resume the connection, and compare the approval catch rate for twenty simulated changes in summary mode and in full argument mode.',
    demo='chapter_11.agent_console',
)
