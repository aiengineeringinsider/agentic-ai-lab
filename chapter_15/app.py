"""Streamlit lab for Chapter 15: Improvement Loops."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=15,
    title='Improvement Loops',
    modules=['chapter_15/improvement_loop.py'],
    exercise='Write twenty `FailureRecord` objects from incidents you have seen, run `FailureTriage` over them, and turn the top class into regression cases with `RegressionCaseBuilder`.',
    demo=None,
)
