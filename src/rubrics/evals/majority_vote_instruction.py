"""Production majority-vote wrapper for the single-LLM BiomniBench-DA instruction judge."""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from langchain_core.runnables import Runnable

from rubrics.config import DEFAULT_JUDGE_MODEL, DEFAULT_JUDGE_PROVIDER
from rubrics.evals.judge_instruction import (
    DEFAULT_INSTRUCTION_EFFORT,
    build_instruction_judge,
    judge_instruction,
)
from rubrics.schemas.audit_instruction import INSTRUCTION_CHECK_FIELDS


def judge_instruction_majority_vote(
    paper_text: str,
    dataset_profile: str,
    instruction_md: str,
    paper_id: str | None = None,
    task_id: str | None = None,
    n_runs: int = 3,
    min_votes: int = 2,
    early_stop: bool = True,
    seeds: tuple[int, ...] = (42, 43, 44),
    judges: list[Runnable] | None = None,
    env_path: Path = Path(".env"),
    effort: str = DEFAULT_INSTRUCTION_EFFORT,
    out_path: Path | str | None = None,
    retries: int = 3,
    max_workers: int | None = None,
) -> dict:
    """Production majority-vote instruction judge.

    With `early_stop=True` (default), runs the minimum deciding batch in parallel (2 runs for 2-of-3)
    and only runs a tiebreaker if they disagree — identical verdict at ~30% lower cost.
    """
    if judges is None:
        run_seeds = [seeds[i] if i < len(seeds) else 42 + i for i in range(n_runs)]
        judges = [build_instruction_judge(env_path=env_path, effort=effort, seed=s) for s in run_seeds]

    def _run_one(idx: int) -> dict:
        audit, score = judge_instruction(
            paper_text=paper_text,
            dataset_profile=dataset_profile,
            instruction_md=instruction_md,
            judge=judges[idx],
            paper_id=paper_id,
            task_id=task_id,
            retries=retries,
        )
        return {"run_index": idx, "score": score, "audit": audit.model_dump()}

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
    fatal_issues = list(dict.fromkeys(issue for r in runs for issue in r["score"]["fatal_issues"]))
    checks = {
        k: sum(r["score"]["checks"][k] for r in runs) >= min_votes
        for k in INSTRUCTION_CHECK_FIELDS
    }
    failed_checks = [k for k in INSTRUCTION_CHECK_FIELDS if not checks[k]]

    result = {
        "task_id": task_id,
        "paper_id": paper_id,
        "judge_model": DEFAULT_JUDGE_MODEL,
        "judge_provider": DEFAULT_JUDGE_PROVIDER,
        "effort": effort,
        "passed": passed,
        "votes_passed": votes_passed,
        "n_runs": n_executed,
        "max_runs": n_runs,
        "min_votes": min_votes,
        "early_stopped": n_executed < n_runs,
        "checks": checks,
        "failed_checks": failed_checks,
        "fatal_issues": fatal_issues,
        "runs": runs,
    }

    if out_path is not None:
        out_file = Path(out_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(json.dumps(result, indent=2), encoding="utf-8")

    return result
