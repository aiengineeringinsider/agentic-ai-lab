"""Streamlit lab for Chapter 09: From One Agent to Many."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=9,
    title='From One Agent to Many',
    modules=['chapter_09/supervisor.py'],
    exercise='Run `Supervisor` over the same goal with stub workers, once with every worker healthy and once with one failing, and watch the budget and coverage numbers. Then give two workers conflicting evidence and see which policy `ConflictResolver` applies.',
    demo=None,
)
