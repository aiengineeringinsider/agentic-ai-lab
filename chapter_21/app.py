"""Streamlit lab for Chapter 21: Autonomous Code Generation."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=21,
    title='Autonomous Code Generation',
    modules=['chapter_21/coding_agent.py'],
    exercise='Build a patch that edits a test file to make it pass, run `PatchIntegrityGuard.check` with and without `allow_test_changes`, and compare the verdicts.',
    demo=None,
)
