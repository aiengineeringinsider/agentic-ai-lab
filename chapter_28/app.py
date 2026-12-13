"""Streamlit lab for Chapter 28: System Design Interview: Agentic Systems."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=28,
    title='System Design Interview: Agentic Systems',
    modules=['chapter_28/design_drills.py'],
    exercise='Pick a prompt from `PROMPTS`, run a forty-five minute drill against the `SCRIPT` timings while recording yourself, transcribe the recording, and score it with `python -m chapter_28.design_drills transcript.txt`.',
    demo='chapter_28.design_drills',
)
