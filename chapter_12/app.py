"""Streamlit lab for Chapter 12: Validation and Measurement."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=12,
    title='Validation and Measurement',
    modules=['chapter_12/eval_harness.py'],
    exercise='Write three `EvalCase` objects with trajectory assertions for a task you know, run them through `TrajectoryEvaluator`, then calibrate `JudgeCalibrator` against twenty labels of your own before trusting the judge.',
    demo=None,
)
