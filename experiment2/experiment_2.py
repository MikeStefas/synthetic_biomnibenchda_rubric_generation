"""Experiment 2: Stage each Dev task -> run `agy` in an isolated 
Docker container -> majority-vote judge -> clean up."""
from __future__ import annotations
import json
import shutil
from pathlib import Path
from tqdm.contrib.concurrent import thread_map
from rubrics import ITER_1_PROMPT, build_judges, judge_rubric_majority_vote
from rubrics.utils.docker_agy import DEFAULT_AUTH_DIR, get_docker_client, login_docker_auth, run_agy_in_docker
from rubrics.utils.stage import add_profile_to_prompt, create_stage_dir
import sys
DATA_DIR = Path("data/real_rubrics")
OUT_ROOT = Path("experiment2/outputs/iter_1")
STAGE_ROOT = Path("experiment2/stage")

MAX_WORKERS = 6  # Safe for 12 CPU threads / 14 GiB RAM (~7.4 GiB free)
MODEL = "gemini-helium-medium"
EFFORT = "medium"

# Dev / Train split: 11 papers / 25 tasks (da-16-1 and da-25-1 are reserved as 2-shot exemplars)
DEV_PAPERS = ("da-1", "da-3", "da-5", "da-8", "da-12", "da-13", "da-16", "da-17", "da-19", "da-25", "da-26")
TWO_SHOT_TASKS = {"da-16-1", "da-25-1"}


def run_one(da_task: str, docker_client, q_judge, s_judge) -> dict | None:
    out_dir = OUT_ROOT / da_task
    out_dir.mkdir(parents=True, exist_ok=True)
    audit_path = out_dir / "audit_majority_vote.json"
    if audit_path.is_file():
        res = json.loads(audit_path.read_text(encoding="utf-8"))
        print(f"[{da_task}] cached: passed={res['passed']} ({res['votes_passed']}/{res['n_runs']}) score={res['mean_score_100']}")
        return res

    task_dir = DATA_DIR / da_task
    stage_dir = create_stage_dir(da_task, data_dir=DATA_DIR, stage_root=STAGE_ROOT)
    try:
        # 1. Generate rubric inside an isolated Docker container (auto-removed when done)
        rub_path = out_dir / "rubric.txt"
        if not rub_path.is_file():
            task_prompt = add_profile_to_prompt(ITER_1_PROMPT.strip(), da_task, data_dir=DATA_DIR)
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


def summarize(results: list[dict]) -> dict:
    n = len(results)
    passed = sum(1 for r in results if r["passed"])
    summary = {
        "scored": n,
        "passed": passed,
        "failed": n - passed,
        "pass_rate_pct": round(passed / n * 100, 1) if n else 0.0,
        "mean_score_100": round(sum(r["mean_score_100"] for r in results) / n, 1) if n else 0.0,
        "mean_quality_score": round(sum(r["mean_quality_score"] for r in results) / n, 1) if n else 0.0,
        "mean_science_score": round(sum(r["mean_science_score"] for r in results) / n, 1) if n else 0.0,
    }
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    (OUT_ROOT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    if not DEFAULT_AUTH_DIR.is_dir() or not any(DEFAULT_AUTH_DIR.iterdir()):
        login_docker_auth()

    tasks = sorted(
        d.name
        for d in DATA_DIR.iterdir()
        if d.is_dir() and "-".join(d.name.split("-")[:2]) in DEV_PAPERS and d.name not in TWO_SHOT_TASKS
    )
    print(f"Running {len(tasks)} Dev tasks -> {OUT_ROOT} (workers={MAX_WORKERS})")

    docker_client = get_docker_client()
    q_judge, s_judge = build_judges()

    raw = thread_map(
        lambda t: run_one(t, docker_client, q_judge, s_judge),
        tasks,
        max_workers=MAX_WORKERS,
        desc="Experiment 2 (Dev)",
    )
    results = [r for r in raw if r is not None]
    if results:
        print("\nSUMMARY:", json.dumps(summarize(results), indent=2))
