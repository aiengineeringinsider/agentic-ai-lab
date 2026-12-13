"""Streamlit lab for Chapter 23: System Design Patterns for Agents."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=23,
    title='System Design Patterns for Agents',
    modules=['chapter_23/patterns.py'],
    exercise='Start with no resilience patterns, inject failures into a stub dependency, and add `CircuitBreaker` only where the failures you observe call for it, rather than in catalogue order.',
    demo=None,
)
