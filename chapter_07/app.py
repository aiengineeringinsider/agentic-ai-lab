"""Streamlit lab for Chapter 07: Knowledge, Memory, and Retrieval."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=7,
    title='Knowledge, Memory, and Retrieval',
    modules=['chapter_07/memory_service.py'],
    exercise='Seed `MemoryService` with a contradictory history, then confirm that supersession produces the newer answer and that the superseded row is still retrievable for audit.',
    demo=None,
)
