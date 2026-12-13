"""Streamlit lab for Chapter 24: Designing for Scale and Resilience."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=24,
    title='Designing for Scale and Resilience',
    modules=['chapter_24/scale_lab.py'],
    exercise='Drive `AdmissionController` with a burst of mixed-priority traffic while slowing the stub provider, and compare what happens when you admit by processor utilisation versus by in-flight concurrency.',
    demo=None,
)
