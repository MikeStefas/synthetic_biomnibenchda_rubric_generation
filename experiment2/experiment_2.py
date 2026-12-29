"""Experiment 2: Stage each Dev task -> run `agy` in an isolated
Docker container -> majority-vote judge -> clean up."""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path
from tqdm.contrib.concurrent import thread_map

from rubrics import build_judges, judge_rubric_majority_vote
from rubrics.prompts import rubric_generator_prompt as rgp
from rubrics.utils.docker_agy import (
    DEFAULT_AUTH_DIR,
    get_docker_client,
    login_docker_auth,
    run_agy_in_docker,
)
from rubrics.utils.stage import add_profile_to_prompt, create_stage_dir

DATA_DIR = Path("data/real_rubrics")
STAGE_ROOT = Path("experiment2/stage")

SPLIT = "eval"  # "dev" (30 tasks) or "eval" (20 tasks)
OUT_ROOT = Path("experiment2/outputs/test_set")
PROMPT_NAME = "ITER_4_PROMPT"

MAX_WORKERS = 6  # Safe for 12 CPU threads / 14 GiB RAM
MODEL = "gemini-helium-medium"
EFFORT: str | None = None
INCLUDE_PAPER = True

DEV_PAPERS = ("da-1", "da-3", "da-5", "da-8", "da-10", "da-12", "da-13", "da-16", "da-17", "da-18", "da-19", "da-25", "da-26")


def get_dev_tasks(data_dir: Path = DATA_DIR) -> list[str]:
    """Return all 30 Dev tasks (strictly Dev papers)."""
    dev_set = set(DEV_PAPERS)
    tasks: list[str] = []
    for d in sorted(data_dir.iterdir()):
        if not d.is_dir():
            continue
        paper_id = "-".join(d.name.split("-")[:2])
        if paper_id in dev_set:
            tasks.append(d.name)
    return tasks


def get_eval_tasks(data_dir: Path = DATA_DIR) -> list[str]:
    """Return the 20 Held-Out Eval tasks (non-Dev papers, 40.0% of all 50)."""
    dev_set = set(DEV_PAPERS)
    tasks: list[str] = []
    for d in sorted(data_dir.iterdir()):
        if not d.is_dir():
            continue
        paper_id = "-".join(d.name.split("-")[:2])
        if paper_id not in dev_set:
            tasks.append(d.name)
    return tasks


def resolve_prompt(prompt_name: str) -> str:
    """Resolve a prompt constant from `rubrics.prompts.rubric_generator_prompt`."""
    if not hasattr(rgp, prompt_name):
        raise ValueError(f"Unknown prompt name: {prompt_name}")
    val = getattr(rgp, prompt_name)
    if not isinstance(val, str):
        raise ValueError(f"Prompt {prompt_name} is not a string")
    return val.strip()


def run_one(
    da_task: str,
    out_root: Path,
    base_prompt: str,
    docker_client,
    q_judge,
    s_judge,
) -> dict | None:
    out_dir = out_root / da_task
    out_dir.mkdir(parents=True, exist_ok=True)
    audit_path = out_dir / "audit_majority_vote.json"
    if audit_path.is_file():
        res = json.loads(audit_path.read_text(encoding="utf-8"))
        print(f"[{da_task}] cached: passed={res['passed']} ({res['votes_passed']}/{res['n_runs']}) score={res['mean_score_100']}")
        return res

    task_dir = DATA_DIR / da_task
    stage_dir = create_stage_dir(da_task, data_dir=DATA_DIR, stage_root=STAGE_ROOT, include_paper=INCLUDE_PAPER)
    try:
        # 1. Generate rubric inside an isolated Docker container (auto-removed when done)
        rub_path = out_dir / "rubric.txt"
        if not rub_path.is_file():
            task_prompt = add_profile_to_prompt(base_prompt, da_task, data_dir=DATA_DIR)
            run_agy_in_docker(
                stage_dir=stage_dir,
                prompt=task_prompt,
                out_path=rub_path,
                model=MODEL,
                effort=EFFORT,
                client=docker_client,
            )

        # 2. Majority-vote judge on host
        profile_file = task_dir / "dataset_profile.txt"
        res = judge_rubric_majority_vote(
            instruction_md=(task_dir / "instruction.md").read_text(encoding="utf-8"),
            rubric_txt=rub_path.read_text(encoding="utf-8"),
            dataset_profile=profile_file.read_text(encoding="utf-8").strip() if profile_file.is_file() else None,
            task_id=da_task,
            q_judge=q_judge,
            s_judge=s_judge,
            out_path=audit_path,
        )
        print(
            f"[{da_task}] passed={res['passed']} ({res['votes_passed']}/{res['n_runs']}) "
            f"score={res['mean_score_100']} q={res['mean_quality_score']} s={res['mean_science_score']}"
        )
        return res
    except Exception as exc:
        print(f"[{da_task}] ERROR: {exc}")
        return None
    finally:
        # 3. Clean staged directory
        shutil.rmtree(stage_dir, ignore_errors=True)


def summarize(
    results: list[dict],
    all_tasks: list[str],
    out_root: Path,
    prompt_name: str,
    elapsed_s: float,
) -> dict:
    n = len(results)
    passed = sum(1 for r in results if r["passed"])
    scored_ids = {r["task_id"] for r in results if "task_id" in r}
    failed_tasks = sorted([r["task_id"] for r in results if not r["passed"] and "task_id" in r])
    errored_tasks = sorted([t for t in all_tasks if t not in scored_ids])

    summary = {
        "prompt_name": prompt_name,
        "model": MODEL,
        "effort": EFFORT,
        "include_paper": INCLUDE_PAPER,
        "total_tasks": len(all_tasks),
        "scored": n,
        "passed": passed,
        "failed": n - passed,
        "pass_rate_pct": round(passed / n * 100, 1) if n else 0.0,
        "mean_score_100": round(sum(r["mean_score_100"] for r in results) / n, 1) if n else 0.0,
        "mean_quality_score": round(sum(r["mean_quality_score"] for r in results) / n, 1) if n else 0.0,
        "mean_science_score": round(sum(r["mean_science_score"] for r in results) / n, 1) if n else 0.0,
        "failed_tasks": failed_tasks,
        "errored_tasks": errored_tasks,
        "elapsed_s": round(elapsed_s, 1),
    }
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    base_prompt = resolve_prompt(PROMPT_NAME)

    if not DEFAULT_AUTH_DIR.is_dir() or not any(DEFAULT_AUTH_DIR.iterdir()):
        login_docker_auth()

    if SPLIT == "dev":
        tasks = get_dev_tasks(DATA_DIR)
    elif SPLIT == "eval":
        tasks = get_eval_tasks(DATA_DIR)
    else:
        raise ValueError(f"Unknown SPLIT: {SPLIT!r} (expected 'dev' or 'eval')")

    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    (OUT_ROOT / "prompt.txt").write_text(base_prompt + "\n", encoding="utf-8")

    print(f"Running {len(tasks)} {SPLIT} tasks -> {OUT_ROOT} (prompt={PROMPT_NAME}, model={MODEL}, effort={EFFORT}, workers={MAX_WORKERS})")

    t0 = time.perf_counter()
    docker_client = get_docker_client()
    q_judge, s_judge = build_judges()

    raw = thread_map(
        lambda t: run_one(t, OUT_ROOT, base_prompt, docker_client, q_judge, s_judge),
        tasks,
        max_workers=MAX_WORKERS,
        desc=f"Exp2 ({OUT_ROOT.name})",
    )
    elapsed_s = time.perf_counter() - t0

    results = [r for r in raw if r is not None]
    if results:
        summary = summarize(results, tasks, OUT_ROOT, PROMPT_NAME, elapsed_s)
        print("\nSUMMARY:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
