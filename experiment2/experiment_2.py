"""Experiment 2: Generate rubrics on the Dev split (11 papers / 30 tasks) and judge vs real rubrics.

Split isolation (zero leakage):
- 2-shot examples (in `TWO_SHOT_EXAMPLES`): da-16-1, da-24-3
- Dev split (this script): da-4, 5, 6, 8, 9, 12, 13, 14, 15, 18, 20 (30 tasks)
- Locked Held-Out Test (NEVER run here): da-1, 3, 10, 11, 17, 19, 25, 26 (18 tasks)
"""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from rubrics.config import get_openrouter_client
from rubrics.evals.llm_scorer_rubric import CHECK_FIELDS, judge_rubric_deepseek
from rubrics.prompts import ITER_1_PROMPT, TWO_SHOT_TEXT
from rubrics.utils.agy_cli import AgyCLI
from rubrics.utils.hf_rubric import fetch_rubric_from_hf
from rubrics.utils.profile_dset import profile_dataset_dir
from rubrics.utils.stage import add_profile_to_prompt, create_stage_dir

DATA_DIR = Path("data/real_rubrics")
OUT_ROOT = Path("experiment2/outputs/iter_1")
STAGE_ROOT = Path("/tmp/rubric_experiment_2")

MAX_WORKERS = 5
MODEL = "gemini-helium-medium"
EFFORT = "medium"

# Exact 11 Dev papers (30 tasks). Excludes 2-shot (da-16, da-24) and Locked Test (da-1,3,10,11,17,19,25,26).
DEV_PAPERS = ("da-4", "da-5", "da-6", "da-8", "da-9", "da-12", "da-13", "da-14", "da-15", "da-18", "da-20")

cli = AgyCLI(model=MODEL, effort=EFFORT)
judge_client = get_openrouter_client()
prompt = ITER_1_PROMPT


def _load_profile(task_dir: Path) -> str | None:
    cached = task_dir / "dataset_profile.txt"
    if cached.is_file():
        return cached.read_text(encoding="utf-8").strip() or None
    return profile_dataset_dir(task_dir / "environment" / "data")


def _load_real_rubric(task_id: str, task_dir: Path) -> str:
    local = task_dir / "rubric.txt"
    if local.is_file():
        return local.read_text(encoding="utf-8")
    return fetch_rubric_from_hf(task_id)


def run_one(da_task: str) -> dict:
    out_dir = OUT_ROOT / da_task
    out_dir.mkdir(parents=True, exist_ok=True)
    comp_path = out_dir / "comparison_deepseek.json"
    if comp_path.is_file():
        score = json.loads(comp_path.read_text(encoding="utf-8"))["score"]
        print(f"[{da_task}] skipped (cached): passed={score['passed']} score={score['score_100']}", flush=True)
        return score

    task_dir = DATA_DIR / da_task
    stage_dir = create_stage_dir(da_task, data_dir=DATA_DIR, stage_root=STAGE_ROOT)
    task_prompt = add_profile_to_prompt(f"{prompt.strip()}\n\n{TWO_SHOT_TEXT}", da_task, data_dir=DATA_DIR)

    rub_path = out_dir / "rubric.txt"
    if not rub_path.is_file():
        rub_path = cli.create_rubric(
            prompt=task_prompt,
            out_path=rub_path,
            cwd=stage_dir,
        )

    _, score = judge_rubric_deepseek(
        instruction_md=(task_dir / "instruction.md").read_text(encoding="utf-8"),
        real_rubric_txt=_load_real_rubric(da_task, task_dir),
        synth_rubric_txt=rub_path.read_text(encoding="utf-8"),
        dataset_profile=_load_profile(task_dir),
        task_id=da_task,
        out_path=comp_path,
        client=judge_client,
    )

    (out_dir / "score.json").write_text(json.dumps(score, indent=2), encoding="utf-8")
    print(
        f"[{da_task}] passed={score['passed']} score={score['score_100']} "
        f"corr={score['correctness_weighted_100']} comp={score['completeness_100']}",
        flush=True,
    )
    return score


def summarize(scores: list[dict]) -> dict:
    n = len(scores)
    passed = sum(1 for s in scores if s["passed"])
    summary = {
        "scored": n,
        "passed": passed,
        "failed": n - passed,
        "pass_rate_pct": round(passed / n * 100, 1) if n else 0.0,
        "mean_score_100": round(sum(s["score_100"] for s in scores) / n, 1) if n else 0.0,
        "mean_correctness_100": round(sum(s["correctness_weighted_100"] for s in scores) / n, 1) if n else 0.0,
        "mean_completeness_100": round(sum(s["completeness_100"] for s in scores) / n, 1) if n else 0.0,
        "balance_passed": sum(1 for s in scores if s["process_heavy_balance"]),
        "total_fatal": sum(s["num_fatal_contradictions"] for s in scores),
        "per_check_means": {
            k: round(sum(s["per_check_rates"][k] for s in scores) / n, 1) if n else 0.0
            for k in CHECK_FIELDS
        },
    }
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    (OUT_ROOT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    tasks = sorted(
        d.name
        for d in DATA_DIR.iterdir()
        if d.is_dir() and "-".join(d.name.split("-")[:2]) in DEV_PAPERS
    )
    print(f"Running {len(tasks)} Dev tasks -> {OUT_ROOT}", flush=True)

    scores: list[dict] = []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futs = {ex.submit(run_one, t): t for t in tasks}
        for fut in as_completed(futs):
            t = futs[fut]
            try:
                scores.append(fut.result())
            except Exception as exc:
                print(f"[{t}] ERROR: {exc}", flush=True)

    if scores:
        print("\nSUMMARY:", json.dumps(summarize(scores), indent=2), flush=True)
