"""Streamlit lab for Chapter 03: Reasoning Models and Test-Time Compute."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=3,
    title='Reasoning Models and Test-Time Compute',
    modules=['chapter_03/reasoning_router.py', 'chapter_03/tokens.py', 'chapter_03/prompting.py'],
    exercise='Score a mix of easy and hard goals with `ComplexityClassifier`, then run `RewooPlanner` on one independent and one dependent goal and inspect the parsed `PlanStep` dependencies. Finally, count tokens for the same request in two languages with `chapter_03/tokens.py`.',
    demo=None,
)
