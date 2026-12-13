"""Streamlit lab for Chapter 17: Responsible AI and Ethics for Agents."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=17,
    title='Responsible AI and Ethics for Agents',
    modules=['chapter_17/responsible_ai.py'],
    exercise='Build a segmented set of `RunOutcome` records, run `TrajectoryFairnessEvaluator`, and compare what an outcome-only report shows against the full trajectory report on the same data.',
    demo=None,
)
