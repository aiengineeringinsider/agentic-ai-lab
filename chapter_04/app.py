"""Streamlit lab for Chapter 04: Agentic Frameworks Deep Dive."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=4,
    title='Agentic Frameworks Deep Dive',
    modules=['chapter_04/durable_graph.py'],
    exercise='Run `build_graph` with a Postgres checkpointer, stop it at the approval interrupt, restart the process, and resume. Inspect the checkpoint table to see exactly what state was persisted at each node boundary.',
    demo=None,
)
