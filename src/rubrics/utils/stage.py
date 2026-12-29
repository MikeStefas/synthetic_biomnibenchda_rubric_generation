"""Helpers for staging isolated task directories and attaching dataset profiles to prompts."""

from __future__ import annotations

import shutil
from pathlib import Path

from rubrics.utils.profile_dset import profile_dataset_dir

DEFAULT_DATA_DIR = Path("data/real_rubrics")
DEFAULT_STAGE_ROOT = Path("/tmp/rubric_stage")


def create_stage_dir(
    task_id: str,
    stage_dir: Path | None = None,
    data_dir: Path = DEFAULT_DATA_DIR,
    stage_root: Path = DEFAULT_STAGE_ROOT,
    include_paper: bool = False,
    example_small: Path | None = None,
    example_big: Path | None = None,
) -> Path:
    """Create an isolated staging folder for one task (never copies rubric.txt/tests)."""
    task_dir = Path(data_dir) / task_id
    out = Path(stage_dir) if stage_dir is not None else Path(stage_root) / task_id

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    shutil.copy2(task_dir / "instruction.md", out / "instruction.md")

    src_data = task_dir / "environment" / "data"
    cached_profile = task_dir / "dataset_profile.txt"
    if src_data.is_dir():
        shutil.copytree(src_data, out / "data")
        prof = profile_dataset_dir(src_data)
        if prof:
            (out / "dataset_profile.txt").write_text(prof, encoding="utf-8")
    elif cached_profile.is_file():
        shutil.copy2(cached_profile, out / "dataset_profile.txt")

    if include_paper:
        paper_id = "-".join(task_id.split("-")[:2])
        shared_paper = Path(data_dir).parent / "papers" / f"{paper_id}.txt"
        local_paper = task_dir / "paper.txt"
        src_paper = shared_paper if shared_paper.is_file() else local_paper
        if src_paper.is_file():
            shutil.copy2(src_paper, out / "paper.txt")

    if example_small or example_big:
        ex_dir = out / "examples"
        ex_dir.mkdir()
        if example_small is not None:
            shutil.copy2(example_small, ex_dir / "small.txt")
        if example_big is not None:
            shutil.copy2(example_big, ex_dir / "big.txt")

    return out


def add_profile_to_prompt(
    base_prompt: str,
    task_id: str,
    data_dir: Path = DEFAULT_DATA_DIR,
) -> str:
    """Append `<dataset_profile>` to the prompt if the task has data files or a cached profile."""
    task_dir = Path(data_dir) / task_id
    cached_profile = task_dir / "dataset_profile.txt"
    if cached_profile.is_file():
        prof = cached_profile.read_text(encoding="utf-8").strip()
    else:
        prof = profile_dataset_dir(task_dir / "environment" / "data")
    if not prof:
        return base_prompt
    return f"{base_prompt.strip()}\n\n<dataset_profile>\n{prof}\n</dataset_profile>"
