"""Streamlit lab for Chapter 14: Cost Optimization and FinOps for Agents."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=14,
    title='Cost Optimization and FinOps for Agents',
    modules=['chapter_14/cost_lab.py'],
    exercise='Replay a workload of your own through `SemanticAnswerCache` and `CostGovernor`, toggle each lever in turn, and produce your own cost waterfall rather than adopting the one printed in this chapter.',
    demo=None,
)
