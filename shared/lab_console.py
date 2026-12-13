"""Shared Streamlit lab console.

Every chapter app uses this instead of hard-coded results: it runs the
chapter's real tests, runs the chapter's demo when the module has one, and
shows the source the book prints.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent

# Pytest -k expression selecting each chapter's tests.
TEST_SELECTORS = {
    **{n: f"chapter_{n:02d} or ch{n:02d}" for n in range(1, 33)},
    33: "ch33 or compaction or ledger or lease",
    34: "ch34 or exchange or mandate",
    35: "ch35 or skill or tool_search",
}


def run_tests(chapter: int, selector: str | None = None) -> tuple[bool, list[tuple[str, str]], str]:
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/unit", "-q", "-rA",
         "-k", selector or TEST_SELECTORS[chapter], "-p", "no:cacheprovider"],
        cwd=ROOT, capture_output=True, text=True, timeout=300,
    )
    rows = re.findall(r"^(PASSED|FAILED|SKIPPED|ERROR)\s+(\S+)", proc.stdout, re.M)
    return proc.returncode == 0, [(name.split("::")[-1], status) for status, name in rows], proc.stdout


def run_demo(module: str, args: list[str] | None = None) -> tuple[int, str]:
    proc = subprocess.run([sys.executable, "-m", module, *(args or [])], cwd=ROOT,
                          capture_output=True, text=True, timeout=300)
    return proc.returncode, (proc.stdout + proc.stderr).strip()


def render_lab(chapter: int, title: str, modules: list[str], exercise: str,
               demo: str | None = None, demo_args: list[str] | None = None,
               selector: str | None = None) -> None:
    st.set_page_config(page_title=f"Chapter {chapter:02d} Lab", layout="wide")
    st.title(f"Chapter {chapter} Lab: {title}")
    st.caption("Agentic AI System Design 2027 · github.com/aiengineeringinsider/agentic-ai-lab")

    run_tab, src_tab, ex_tab = st.tabs(["Run", "Source", "Exercise"])
    with run_tab:
        if st.button("Run this chapter's tests", key=f"tests_{chapter}"):
            ok, rows, raw = run_tests(chapter, selector)
            (st.success if ok else st.error)(
                f"{sum(s == 'PASSED' for _, s in rows)} passed, "
                f"{sum(s in ('FAILED', 'ERROR') for _, s in rows)} failed, "
                f"{sum(s == 'SKIPPED' for _, s in rows)} skipped")
            st.table([{"test": n, "result": s} for n, s in rows])
            with st.expander("pytest output"):
                st.code(raw)
        if demo:
            if st.button(f"Run demo: python -m {demo}", key=f"demo_{chapter}"):
                code, out = run_demo(demo, demo_args)
                (st.code if code == 0 else st.error)(out or "(no output)")
    with src_tab:
        for rel in modules:
            st.subheader(rel)
            lang = {"ts": "typescript", "yml": "yaml", "yaml": "yaml"}.get(rel.rsplit(".", 1)[-1], "python")
            st.code((ROOT / rel).read_text(encoding="utf-8"), language=lang)
    with ex_tab:
        st.markdown(exercise)
