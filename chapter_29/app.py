"""Streamlit lab for Chapter 29: Behavioural and Craft Questions."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=29,
    title='Behavioural and Craft Questions',
    modules=['chapter_29/story_bank.py'],
    exercise='Write your twelve stories as JSON in the five-part structure, score them with `python -m chapter_29.story_bank stories.json`, and fix every story that reads as firefighting or unsubstantiated.',
    demo='chapter_29.story_bank',
)
