"""Streamlit lab for Chapter 35: Skills, Tool Search, and the Open Agent Stack."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=35,
    title='Skills, Tool Search, and the Open Agent Stack',
    modules=['chapter_35/skills.py', 'chapter_35/tool_search.py', 'chapter_35/lockfile.py', 'chapter_35/scenarios.py'],
    exercise='Run \\code{python -m chapter\\_35.scenarios} to execute the progressive disclosure, tool search, and drift fixtures, then the poisoned-description and rug-pull scenarios, and confirm the platform refuses each one before the model sees it. Compare the index size with the size of one loaded skill body.',
    demo='chapter_35.scenarios',
)
