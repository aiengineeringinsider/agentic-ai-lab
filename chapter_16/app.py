"""Streamlit lab for Chapter 16: Protecting Agentic Systems."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=16,
    title='Protecting Agentic Systems',
    modules=['chapter_16/defenses.py'],
    exercise='Write a small attack corpus of your own (exfiltration URLs, rendered images, injected instructions), run it through `EgressFirewall` and `TrifectaGuard` with each layer enabled on its own, and tabulate the residual success rate per configuration.',
    demo=None,
)
