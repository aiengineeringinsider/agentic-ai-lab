"""Deployment and operations lab (Chapter 32)."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.lab_console import render_lab

render_lab(
    chapter=32,
    title="Deployment, operations, and lessons learned",
    modules=["agentops/api/authz.py", "deploy/docker-compose.yml", "deploy/README.md"],
    exercise='Use `deploy/docker-compose.yml` as the reference topology: write the Dockerfiles, `init.sql`, and collector configuration it names for your build, deploy the stack, inject each incident class, and record your time to containment for each runbook.',
    selector="chapter_32",
)
