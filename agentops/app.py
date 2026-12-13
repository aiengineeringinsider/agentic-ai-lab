"""AgentOps Studio capstone lab (Chapters 30 and 31)."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=30,
    title="AgentOps Studio capstone",
    modules=["agentops/core/state.py", "agentops/graph/build.py", "agentops/tools/registry.py",
             "agentops/ingest/pipeline.py", "agentops/eval/gate.py"],
    exercise='Start from `agentops/core/state.py` and `agentops/graph/build.py`, then build the remaining modules in the layout above in the order of the build plan, keeping the tests green after each week.\\n\\nUsing `agentops/ingest/pipeline.py`, measure the recall ceiling on your own corpus with naive chunking and with structure-aware chunking, and record both numbers in your write-up.',
    selector="chapter_30 or chapter_31",
)
