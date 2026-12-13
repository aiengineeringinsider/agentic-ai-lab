"""Streamlit lab for Chapter 33: Long-Horizon Agents: Harnesses, Compaction, and Durable Autonomy."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=33,
    title='Long-Horizon Agents: Harnesses, Compaction, and Durable Autonomy',
    modules=['chapter_33/compaction.py', 'chapter_33/lease.py', 'chapter_33/scenarios.py'],
    exercise="Run \\code{python -m chapter\\_33.scenarios} to play the migration fixture end to end: worker A pauses, its lease expires, worker B takes over, and A then tries to write. Confirm that no milestone is repeated, that A's stale write is refused by the fence, and that the compacted summary carries the lowest trust label of its inputs. Then change \\code{pause\\_at} and run it again.",
    demo='chapter_33.scenarios',
)
