"""Production majority-vote & batch wrappers for the reference-free 2-Auditor rubric judge."""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from rubrics.config import DEFAULT_JUDGE_MODEL, DEFAULT_JUDGE_PROVIDER
from rubrics.evals.dual_judge_rubric import (
    DEFAULT_QUALITY_EFFORT,
    DEFAULT_SCIENCE_EFFORT,
    build_judges,
    judge_rubric,
)


def judge_rubric_majority_vote(
    instruction_md: str,
    rubric_txt: str,
    dataset_profile: str | None = None,
    task_id: str | None = None,
    n_runs: int = 3,
    min_votes: int = 2,
    early_stop: bool = True,
    q_judge=None,
    s_judge=None,
    out_path: Path | str | None = None,
    retries: int = 3,
    max_workers: int | None = None,
    **score_kwargs,
) -> dict:
    """Production majority-vote judge.

    With `early_stop=True` (default), runs the minimum deciding batch in parallel (2 runs for 2-of-3)
    and only runs a tiebreaker if they disagree — identical verdict at ~30% lower cost.
    """
    if q_judge is None or s_judge is None:
        q_judge, s_judge = build_judges()

    def _run_one(_: int) -> dict:
        quality, science, score = judge_rubric(
            instruction_md=instruction_md,
            rubric_txt=rubric_txt,
            q_judge=q_judge,
            s_judge=s_judge,
            dataset_profile=dataset_profile,
            task_id=task_id,
            retries=retries,
            **score_kwargs,
        )
        return {
            "score": score,
            "quality_audit": quality.model_dump(),
            "science_audit": science.model_dump(),
        }

    def _is_decided(runs_so_far: list[dict]) -> bool:
        vp = sum(1 for r in runs_so_far if r["score"]["passed"])
        vf = len(runs_so_far) - vp
        return vp >= min_votes or vf > (n_runs - min_votes)

    if early_stop:
        initial = min(min_votes, n_runs - min_votes + 1)
        with ThreadPoolExecutor(max_workers=max_workers or initial) as pool:
            runs = list(pool.map(_run_one, range(initial)))
        while len(runs) < n_runs and not _is_decided(runs):
            runs.append(_run_one(len(runs)))
    else:
        with ThreadPoolExecutor(max_workers=max_workers or n_runs) as pool:
            runs = list(pool.map(_run_one, range(n_runs)))

    n_executed = len(runs)
    votes_passed = sum(1 for r in runs if r["score"]["passed"])
    passed = votes_passed >= min_votes
    hard_fail_reasons = list(dict.fromkeys(reason for r in runs for reason in r["score"]["hard_fail_reasons"]))

    result = {
        "task_id": task_id,
        "judge_model": DEFAULT_JUDGE_MODEL,
        "judge_provider": DEFAULT_JUDGE_PROVIDER,
        "efforts": {"quality": DEFAULT_QUALITY_EFFORT, "science": DEFAULT_SCIENCE_EFFORT},
        "passed": passed,
        "votes_passed": votes_passed,
        "n_runs": n_executed,
        "max_runs": n_runs,
        "min_votes": min_votes,
        "early_stopped": n_executed < n_runs,
        "mean_score_100": round(sum(r["score"]["score_100"] for r in runs) / n_executed, 1),
        "mean_quality_score": round(sum(r["score"]["quality_score"] for r in runs) / n_executed, 1),
        "mean_science_score": round(sum(r["score"]["science_score"] for r in runs) / n_executed, 1),
        "hard_fail_reasons": hard_fail_reasons,
        "runs": runs,
    }

    if out_path is not None:
        out_file = Path(out_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(json.dumps(result, indent=2), encoding="utf-8")

    return result

