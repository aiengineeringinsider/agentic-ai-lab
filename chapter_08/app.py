"""Streamlit lab for Chapter 08: Learning in Agentic Systems."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=8,
    title='Learning in Agentic Systems',
    modules=['chapter_08/skill_library.py'],
    exercise='Feed `SkillLibrary.consider` a set of successful trajectories, then evaluate a promoted skill once on the runs it came from and once on held-out cases, and compare the two numbers.',
    demo=None,
)
