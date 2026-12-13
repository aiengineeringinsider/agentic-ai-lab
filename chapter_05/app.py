"""Streamlit lab for Chapter 05: Tool Use and the Agent-Computer Interface."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=5,
    title='Tool Use and the Agent-Computer Interface',
    modules=['chapter_05/tool_gateway.py'],
    exercise='Register a tool with a deliberately loose schema in `ToolGateway`, send it a batch of malformed arguments, and record how many pass validation. Tighten the schema and send the same batch again.',
    demo=None,
)
