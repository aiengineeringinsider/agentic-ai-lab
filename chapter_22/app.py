"""Streamlit lab for Chapter 22: Agentic RAG and Dynamic Knowledge Graphs."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=22,
    title='Agentic RAG and Dynamic Knowledge Graphs',
    modules=['chapter_22/agentic_retrieval.py'],
    exercise='Run `AdaptiveRetrievalPolicy` over twenty questions you label yourself, record the strategy it chooses for each, then skip the grading step and count how many answers lose their grounding.',
    demo=None,
)
