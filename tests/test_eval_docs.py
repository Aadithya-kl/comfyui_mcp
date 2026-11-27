"""Guard the eval run examples in the docs against retired model IDs.

A copy-pasted eval command that names a retired cloud model fails with
HTTP 410 before any question runs, so the documented examples must only
name models that still serve, and the Phase 4 example must name the same
model everywhere it is documented.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Files that carry copy-pasteable ``inspect eval`` / multi-model commands.
EVAL_DOC_FILES = (
    "README.md",
    "AGENTS.md",
    "evals/comfyui_mcp_task.py",
    "scripts/run_multimodel_eval.py",
    ".opencode/rules/workflow.md",
)

# Model IDs retired upstream; add here when a provider retires one (#217).
RETIRED_MODELS = frozenset(
    {
        "ollama/qwen3-coder:480b-cloud",  # retired 2026-07-15, HTTP 410
    }
)

_MODEL_ID = re.compile(r"\b(?:ollama|anthropic|openai)/[\w.\-]+(?::[\w.\-]+)?")
_PHASE4_SINGLE = re.compile(
    r"inspect eval evals/comfyui_mcp_task\.py(?:@comfyui_mcp_phase4)?\s*\\?\s*"
    r"--model\s+(\S+)"
)


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_eval_examples_do_not_name_retired_models() -> None:
    offenders = [
        f"{rel}: {model}"
        for rel in EVAL_DOC_FILES
        for model in _MODEL_ID.findall(_read(rel))
        if model in RETIRED_MODELS
    ]
    assert offenders == [], f"retired eval models still documented: {offenders}"


def test_phase4_example_model_matches_across_docs() -> None:
    found = [
        (rel, model)
        for rel in EVAL_DOC_FILES
        for model in _PHASE4_SINGLE.findall(_read(rel).replace("\\\\", "\\"))
    ]
    documented_in = {rel for rel, _ in found}
    assert {
        "AGENTS.md",
        "evals/comfyui_mcp_task.py",
        ".opencode/rules/workflow.md",
    } <= documented_in
    assert len({model for _, model in found}) == 1, f"Phase 4 example models disagree: {found}"
