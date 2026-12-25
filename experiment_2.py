"""Experiment 1: 5-iteration loop across all 10 dev tasks.

Each iteration:
1. Generate all 10 rubrics in isolated dirs using `prompt_{n}.txt` (leave-one-paper-out 2-shot).
2. Judge all 10 rubrics with `judge_rubric_deepseek` (`deepseek/deepseek-v4.1-flash`, `relace/prime`, `temp=0.0`).
3. Aggregate non-leaking failures across all 10 tasks and ask `AgyCLI` to write `prompt_{n+1}.txt`.
"""

from __future__ import annotations

import json
import os
import shutil
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from rubrics.config import get_openrouter_client
from rubrics.evals.llm_scorer_rubric import judge_rubric_deepseek
from rubrics.prompts import ITER_1_PROMPT, TWO_SHOT_TEXT
from rubrics.schemas.rubric_comparison import RubricComparison
from rubrics.utils.agy_cli import AgyCLI
from rubrics.utils.hf_rubric import fetch_rubric_from_hf
from rubrics.utils.profile_dset import profile_dataset_dir
from rubrics.utils.txt_to_rubric import txt_to_rubric

DATA_DIR = Path("data")
OUT_ROOT = Path("outputs/experiment_1")
STAGE_ROOT = Path("/tmp/rubric_experiment_1")
PROMPTS_DIR = Path("src/rubrics/prompts")

MAX_WORKERS = 5
MODEL = "gemini-helium-medium"
EFFORT = "medium"

CHECKS = (
    "decision_point",
    "correct",
    "checkable",
    "distinct_levels",
    "fair",
    "unique",
    "anti_hacking",
    "proportional_weight",
)

                                                                                                                                               
cli = AgyCLI(model=MODEL, effort=EFFORT)
judge_client = get_openrouter_client()
prompt = ITER_1_PROMPT

def create_stage_dir(
    task_id: str,
    stage_dir: Path | None = None,
    data_dir: Path = DATA_DIR,
    include_paper: bool = False,
    example_small: Path | None = None,
    example_big: Path | None = None,
) -> Path:
    """Create an isolated staging folder for one task (never copies rubric.txt/tests)."""
    task_dir = data_dir / task_id
    out = stage_dir if stage_dir is not None else STAGE_ROOT / task_id
    
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    shutil.copy2(task_dir / "instruction.md", out / "instruction.md")

    src_data = task_dir / "environment" / "data"
    if src_data.is_dir():
        shutil.copytree(src_data, out / "data")
        prof = profile_dataset_dir(src_data)
        if prof:
            (out / "dataset_profile.txt").write_text(prof, encoding="utf-8")

    if include_paper and (task_dir / "paper.txt").is_file():
        shutil.copy2(task_dir / "paper.txt", out / "paper.txt")

    if example_small or example_big:
        ex_dir = out / "examples"
        ex_dir.mkdir()
        if example_small is not None:
            shutil.copy2(example_small, ex_dir / "small.txt")
        if example_big is not None:
            shutil.copy2(example_big, ex_dir / "big.txt")

    return out


def add_profile_to_prompt(base_prompt: str, task_id: str, data_dir: Path = DATA_DIR) -> str:
    """Append `<dataset_profile>` to the prompt if the task has data files."""
    prof = profile_dataset_dir(data_dir / task_id / "environment" / "data")
    if not prof:
        return base_prompt
    return f"{base_prompt.strip()}\n\n<dataset_profile>\n{prof}\n</dataset_profile>"


def run_one(da_task: str) -> None:
    out_dir = OUT_ROOT / da_task
    out_dir.mkdir(parents=True, exist_ok=True)
    comp_path = out_dir / "comparison_deepseek.json"
    if comp_path.is_file():
        print(f"[{da_task}] already done, skipping.", flush=True)
        return

    # create staged workdir for agy
    stage_dir = create_stage_dir(da_task)

    # base prompt + 2-shot held-out examples + dataset profile
    task_prompt = add_profile_to_prompt(f"{prompt.strip()}\n\n{TWO_SHOT_TEXT}", da_task)

    rub_path = out_dir / "rubric.txt"
    if not rub_path.is_file():
        rub_path = cli.create_rubric(
            prompt=task_prompt,
            out_path=rub_path,
            cwd=stage_dir,
        )

    task_dir = DATA_DIR / da_task

    comp, score = judge_rubric_deepseek(
        instruction_md=(task_dir / "instruction.md").read_text(encoding="utf-8"),
        real_rubric_txt=fetch_rubric_from_hf(da_task),
        synth_rubric_txt=rub_path.read_text(encoding="utf-8"),
        dataset_profile=profile_dataset_dir(task_dir / "environment" / "data"),
        task_id=da_task,
        out_path=comp_path,
        client=judge_client,
    )

    (out_dir / "score.json").write_text(json.dumps(score, indent=2), encoding="utf-8")
    print(f"[{da_task}] passed={score['passed']} score={score['score_100']} correctness={score['correctness_weighted_100']} completeness={score['completeness_100']}", flush=True)


tasks = [d for d in os.listdir("data") if "da-" in d]
with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
    futs = {ex.submit(run_one, t): t for t in tasks}
    for fut in as_completed(futs):
        t = futs[fut]
        try:
            fut.result()
        except Exception as exc:
            print(f"[{t}] ERROR: {exc}", flush=True)
