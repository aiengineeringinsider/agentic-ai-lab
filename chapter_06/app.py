"""Streamlit lab for Chapter 06: Orchestration and Context Engineering."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=6,
    title='Orchestration and Context Engineering',
    modules=['chapter_06/context_assembler.py'],
    exercise="Build a twelve-step history, assemble it once with section budgets and once with global truncation, and confirm that the policy section disappears from the global-truncation output, which is the case study's failure.",
    demo=None,
)
