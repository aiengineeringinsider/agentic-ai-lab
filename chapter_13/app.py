"""Streamlit lab for Chapter 13: Monitoring and Observability in Production."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=13,
    title='Monitoring and Observability in Production',
    modules=['chapter_13/telemetry.py'],
    exercise='Generate a few hundred synthetic `RunSummary` records with your own error mix, run them through `TailSampler.decide`, and confirm that every failed, guarded, or rejected run is kept while healthy runs are sampled.',
    demo=None,
)
