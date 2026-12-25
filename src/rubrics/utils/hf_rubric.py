"""Fetch a single task's real rubric.txt directly from HuggingFace into memory (never saved to disk)."""

from __future__ import annotations

import os
import urllib.request
from pathlib import Path

HF_DATASET = "phylobio/BiomniBench-DA"
HF_REVISION = "main"


def _get_hf_token() -> str | None:
    tok = os.environ.get("HF_TOKEN", "").strip()
    if tok:
        return tok
    tok_path = Path.home() / ".cache" / "huggingface" / "token"
    if tok_path.is_file():
        return tok_path.read_text(encoding="utf-8").strip() or None
    return None


def fetch_rubric_from_hf(
    task_id: str,
    repo_id: str = HF_DATASET,
    revision: str = HF_REVISION,
    timeout: int = 20,
) -> str:
    """Return `<task_id>/tests/rubric.txt` (or `<task_id>/rubric.txt` fallback) from HuggingFace in memory."""
    headers = {"User-Agent": "rubrics-pipeline/0.1"}
    token = _get_hf_token()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    last_err: Exception | None = None
    for rel_path in (f"{task_id}/tests/rubric.txt", f"{task_id}/rubric.txt"):
        url = f"https://huggingface.co/datasets/{repo_id}/resolve/{revision}/{rel_path}"
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code == 404:
                continue
            raise
    raise RuntimeError(f"Could not find rubric.txt for {task_id} on {repo_id}: {last_err}")
