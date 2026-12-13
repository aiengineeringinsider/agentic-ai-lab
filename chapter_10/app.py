"""Streamlit lab for Chapter 10: Agent Communication Protocols."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=10,
    title='Agent Communication Protocols',
    modules=['chapter_10/protocols.py'],
    exercise='Connect `HardenedMcpClient` to a stub transport, then change one tool description and confirm the pin check refuses the connection before any call is made.',
    demo=None,
)
