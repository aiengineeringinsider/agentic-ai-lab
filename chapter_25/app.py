"""Streamlit lab for Chapter 25: Case Studies: Production Agentic Systems."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=25,
    title='Case Studies: Production Agentic Systems',
    modules=['chapter_25/case_studies.py'],
    exercise="Run `python -m chapter_25.case_studies` to print each case's decisions, then change one requirement number, for example `python -m chapter_25.case_studies support cost_ceiling_usd=0.50`, and read which decisions are invalidated.",
    demo='chapter_25.case_studies',
)
