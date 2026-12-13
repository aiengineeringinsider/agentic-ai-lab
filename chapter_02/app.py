"""Streamlit lab for Chapter 02: Designing Agent Systems."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=2,
    title='Designing Agent Systems',
    modules=['chapter_02/design_console.py'],
    exercise="Feed `DegradationController.select` a `Capability` snapshot for each failure you can imagine, one dependency at a time, and write down which `Rung` it picks. Then find a combination where the rung you would choose by hand differs from the controller's, and decide which of you is right.",
    demo=None,
)
