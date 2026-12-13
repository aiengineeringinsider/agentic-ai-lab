"""Streamlit lab for Chapter 20: Edge, On-Device, and Embedded Agents."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=20,
    title='Edge, On-Device, and Embedded Agents',
    modules=['chapter_20/edge_agent.py'],
    exercise='Measure tokens per second at each precision your hardware supports with a local model, then feed those numbers into `LocalFirstRouter.decide` and see where the cloud escalation boundary moves.',
    demo=None,
)
