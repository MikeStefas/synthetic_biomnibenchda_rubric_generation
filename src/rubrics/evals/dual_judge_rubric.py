"""Production reference-free 2-Auditor rubric judge (Auditor A Quality + Auditor B Science)."""

from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from langchain_core.runnables import Runnable

from rubrics.config import (
    DEFAULT_JUDGE_MODEL,
    DEFAULT_JUDGE_PROVIDER,
    get_openrouter_client,
)
from rubrics.prompts.rubric_judge_dual_prompt import (
    QUALITY_PROMPT,
    QUALITY_USER_SUFFIX,
    SCIENCE_PROMPT,
    SCIENCE_USER_SUFFIX,
    make_user_block,
)
from rubrics.schemas.dual_audit_rubric import QualityAudit, ScienceAudit

CHECK_FIELDS: tuple[str, ...] = (
    "decision_point",
    "checkable",
    "distinct_levels",
    "fair",
    "unique",
    "anti_hacking",
    "proportional_weight",
)

# Best production defaults from Experiment 1.5 (Dev 94.0%, Unseen 90.7% on 2-of-3 majority vote)
DEFAULT_QUALITY_EFFORT = "low"
DEFAULT_SCIENCE_EFFORT = "max"


def score_quality(
    quality: QualityAudit,
    min_quality: float = 85.0,
    weighted: bool = True,
) -> tuple[float, list[dict], list[str]]:
    """Score Auditor A (0-100) and collect any quality hard-fail reasons."""
    criterion_scores: list[dict] = []
    weighted_sum = 0.0
    total_weight = 0.0

    for c in quality.criteria_audits:
        failed = [f for f in CHECK_FIELDS if not getattr(c, f).passed]
        score = (len(CHECK_FIELDS) - len(failed)) / len(CHECK_FIELDS) * 100.0
        # Weighted uses criterion [A] points (0-pt penalty criteria get 10); unweighted uses 1.0
        weight = float(c.a_points or 10) if weighted else 1.0
        weighted_sum += weight * score
        total_weight += weight
        criterion_scores.append(
            {
                "criterion_index": c.criterion_index,
                "a_points": c.a_points,
                "score_100": round(score, 1),
                "failed_checks": failed,
            }
        )

    quality_score = round(weighted_sum / total_weight, 1) if total_weight else 0.0

    fails: list[str] = []
    if not quality.process_heavy_balance.passed:
        fails.append("prose/execution balance failed")
    if not (
        quality.notes_audit.passed
        and quality.notes_audit.consistent_with_criteria
        and quality.notes_audit.no_unfair_or_uncheckable_rules
    ):
        fails.append("notes_audit failed")
    if quality_score < min_quality:
        fails.append(f"quality_score {quality_score} < {min_quality}")
    if sum("unique" in c["failed_checks"] for c in criterion_scores) >= 2:
        fails.append("duplicate criteria")
    for c in criterion_scores:
        if "fair" in c["failed_checks"]:
            fails.append(f"C{c['criterion_index']} failed fair")
        # Major criteria (>=10 pt) fail on >=2 bad checks; small criteria (<10 pt) fail on >=3
        if len(c["failed_checks"]) >= (2 if c["a_points"] >= 10 else 3):
            fails.append(f"C{c['criterion_index']} failed {len(c['failed_checks'])} checks")

    return quality_score, criterion_scores, fails


def score_science(
    science: ScienceAudit,
    min_completeness: float = 85.0,
    fatal_penalty: float = 35.0,
    minor_penalty: float = 3.0,
) -> tuple[float, float, list[str]]:
    """Score Auditor B (0-100) and collect any science hard-fail reasons."""
    cps = science.required_checkpoints
    completeness = round(sum(cp.covered for cp in cps) / len(cps) * 100.0, 1) if cps else 0.0

    all_issues = science.method_and_math_issues + science.data_grounding_issues + science.omitted_critical_steps
    n_fatal = sum(i.severity == "fatal" for i in all_issues)
    n_minor = sum(i.severity == "minor" for i in all_issues)

    fails: list[str] = []
    if completeness < min_completeness:
        fails.append(f"completeness {completeness} < {min_completeness}")
    if n_fatal > 0:
        fails.append(f"{n_fatal} fatal science/data issue(s)")
    if not science.notes_science_audit.passed:
        fails.append("notes_science_audit failed")

    # Start from completeness %, deduct fatal_penalty per fatal (and for failed notes_science_audit) and minor_penalty per minor
    n_notes_fatal = 0 if science.notes_science_audit.passed else 1
    science_score = max(0.0, round(completeness - fatal_penalty * (n_fatal + n_notes_fatal) - minor_penalty * n_minor, 1))
    return science_score, completeness, fails


def score_audit(
    quality: QualityAudit,
    science: ScienceAudit,
    pass_threshold: float = 90.0,
    quality_weight: float = 0.6,
    min_quality: float = 85.0,
    min_completeness: float = 85.0,
    weighted: bool = True,
    fatal_penalty: float = 35.0,
    minor_penalty: float = 3.0,
) -> dict:
    """Combine Quality + Science scores and require zero hard-fails."""
    quality_score, criterion_scores, q_fails = score_quality(
        quality,
        min_quality=min_quality,
        weighted=weighted,
    )
    science_score, completeness, s_fails = score_science(
        science,
        min_completeness=min_completeness,
        fatal_penalty=fatal_penalty,
        minor_penalty=minor_penalty,
    )
    final_score = round(quality_weight * quality_score + (1.0 - quality_weight) * science_score, 1)

    return {
        "passed": (final_score >= pass_threshold) and not q_fails and not s_fails,
        "passed_quality": not q_fails,
        "passed_science": not s_fails,
        "passed_notes": quality.notes_audit.passed and science.notes_science_audit.passed,
        "score_100": final_score,
        "quality_score": quality_score,
        "science_score": science_score,
        "completeness_100": completeness,
        "criterion_scores": criterion_scores,
        "hard_fail_reasons": q_fails + s_fails,
    }


def rescore_audit_json(data: dict, **score_kwargs) -> dict:
    """Re-score a previously saved judge JSON payload under custom `score_audit` parameters."""
    quality = QualityAudit.model_validate(data["quality_audit"])
    science = ScienceAudit.model_validate(data["science_audit"])
    return score_audit(quality, science, **score_kwargs)


def build_judges(env_path: Path = Path(".env")):
    """Build structured-output `(q_judge, s_judge)` runnables using production efforts (`low` / `max`)."""
    q_llm = get_openrouter_client(env_path=env_path, effort=DEFAULT_QUALITY_EFFORT)
    s_llm = get_openrouter_client(env_path=env_path, effort=DEFAULT_SCIENCE_EFFORT)
    q_judge = q_llm.with_structured_output(QualityAudit, include_raw=True)
    s_judge = s_llm.with_structured_output(ScienceAudit, include_raw=True)
    return q_judge, s_judge


def call_structured(judge: Runnable, system_prompt: str, user_msg: str, retries: int = 3):
    """Invoke a `with_structured_output(..., include_raw=True)` judge with exponential backoff."""
    for attempt in range(retries):
        try:
            res = judge.invoke([{"role": "system", "content": system_prompt}, {"role": "user", "content": user_msg}])
            if res["parsed"] is not None:
                return res["parsed"]
            raise RuntimeError(f"Parse failed: {res.get('parsing_error')}")
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** (attempt + 1))
    raise RuntimeError("Unreachable")


def judge_rubric(
    instruction_md: str,
    rubric_txt: str,
    q_judge: Runnable,
    s_judge: Runnable,
    dataset_profile: str | None = None,
    task_id: str | None = None,
    out_path: Path | str | None = None,
    retries: int = 3,
    **score_kwargs,
) -> tuple[QualityAudit, ScienceAudit, dict]:
    """Run one full pass of Auditor A (Quality) + Auditor B (Science) on a single rubric."""
    user_block = make_user_block(instruction_md, rubric_txt, task_id=task_id, dataset_profile=dataset_profile)

    with ThreadPoolExecutor(max_workers=2) as pool:
        q_fut = pool.submit(call_structured, q_judge, QUALITY_PROMPT, user_block + QUALITY_USER_SUFFIX, retries)
        s_fut = pool.submit(call_structured, s_judge, SCIENCE_PROMPT, user_block + SCIENCE_USER_SUFFIX, retries)
        quality, science = q_fut.result(), s_fut.result()

    score = score_audit(quality, science, **score_kwargs)

    if out_path is not None:
        out_file = Path(out_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(
            json.dumps(
                {
                    "task_id": task_id,
                    "judge_model": DEFAULT_JUDGE_MODEL,
                    "judge_provider": DEFAULT_JUDGE_PROVIDER,
                    "score": score,
                    "quality_audit": quality.model_dump(),
                    "science_audit": science.model_dump(),
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    return quality, science, score

