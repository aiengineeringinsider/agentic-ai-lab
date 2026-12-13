"""Streamlit lab for Chapter 19: Computer Use and Multimodal Agents."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=19,
    title='Computer Use and Multimodal Agents',
    modules=['chapter_19/computer_use.py'],
    exercise='Drive `ComputerUseExecutor` over a twenty-action stub task with and without per-step verification, then compare your measured end-to-end success against the arithmetic in the reliability table in Chapter 19.',
    demo=None,
)
