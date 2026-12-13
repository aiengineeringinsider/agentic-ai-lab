"""Streamlit lab for Chapter 27: Technical Interview: Concepts and Coding."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=27,
    title='Technical Interview: Concepts and Coding',
    modules=['chapter_27/drills.py'],
    exercise="Re-implement `retry_typed`, `reciprocal_rank_fusion`, `EventStreamParser`, and `NoProgressDetector` from a blank file under a thirty-minute timer, then run the chapter's tests against your versions.",
    demo=None,
)
