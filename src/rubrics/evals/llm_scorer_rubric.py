"""Deterministic Python scorer and DeepSeek OpenRouter judge for RubricComparison."""

from __future__ import annotations

import json
import time
from pathlib import Path

from langchain_openai import ChatOpenAI

from rubrics.config import (
    DEFAULT_JUDGE_MODEL,
    DEFAULT_JUDGE_PROVIDER,
    get_openrouter_client,
)
from rubrics.prompts.rubric_judge_prompt import build_rubric_comparison_messages
from rubrics.schemas.rubric_comparison import RubricComparison

CHECK_FIELDS: tuple[str, ...] = (
    "decision_point",
    "correct",
    "checkable",
    "distinct_levels",
    "fair",
    "unique",
    "anti_hacking",
    "proportional_weight",
)


def score_rubric_comparison(
    comparison: RubricComparison,
    pass_threshold: float = 90.0,
    min_correctness: float = 95.0,
    min_completeness: float = 85.0,
    correctness_weight: float = 0.6,
) -> dict:
    """Compute deterministic 0-100 correctness, completeness, combined score, and strict hard-fail gates."""
    audits = comparison.criteria_audits
    n_crits = len(audits)
    # Per-check pass rates across criteria & point-weighted criterion correctness
    per_check_hits: dict[str, int] = {f: 0 for f in CHECK_FIELDS}
    criterion_scores: list[dict] = []
    weighted_num = 0.0
    weighted_den = 0.0
    total_passed_checks = 0
    total_checks = n_crits * len(CHECK_FIELDS)

    for ca in audits:
        failed_checks: list[str] = []
        passed_here = 0
        for field_name in CHECK_FIELDS:
            item = getattr(ca, field_name)
            if item.passed:
                per_check_hits[field_name] += 1
                passed_here += 1
            else:
                failed_checks.append(field_name)

        total_passed_checks += passed_here
        frac = passed_here / len(CHECK_FIELDS)
        # Give Source Reliability (a_points=0) a modest weight of 10 so its checks still count
        weight = float(ca.a_points) if ca.a_points > 0 else 10.0
        weighted_num += weight * frac
        weighted_den += weight

        criterion_scores.append(
            {
                "criterion_index": ca.criterion_index,
                "criterion_title": ca.criterion_title,
                "a_points": ca.a_points,
                "passed_checks": passed_here,
                "total_checks": len(CHECK_FIELDS),
                "score_100": round(frac * 100.0, 1),
                "failed_checks": failed_checks,
            }
        )

    correctness_unweighted = round((total_passed_checks / total_checks) * 100.0, 1) if total_checks else 0.0
    correctness_weighted = round((weighted_num / weighted_den) * 100.0, 1) if weighted_den else 0.0
    per_check_rates = {
        f: round((per_check_hits[f] / n_crits) * 100.0, 1) if n_crits else 0.0 for f in CHECK_FIELDS
    }

    # Reference checkpoint completeness
    ref_cov = comparison.reference_coverage
    covered_count = sum(1 for r in ref_cov if r.covered)
    completeness_100 = round((covered_count / len(ref_cov)) * 100.0, 1) if ref_cov else 100.0
    missing_checkpoints = [r.checkpoint for r in ref_cov if not r.covered]

    # Combined 0-100 score
    completeness_weight = 1.0 - correctness_weight
    score_100 = round(correctness_weight * correctness_weighted + completeness_weight * completeness_100, 1)

    # Strict hard-fail gates
    hard_fail_reasons: list[str] = []
    if comparison.fatal_contradictions:
        hard_fail_reasons.append(f"{len(comparison.fatal_contradictions)} fatal contradiction(s)")
    if not comparison.process_heavy_balance.passed:
        hard_fail_reasons.append("process_heavy_balance failed (<65 execution/quantitative pts or >35 pure prose)")
    if correctness_weighted < min_correctness:
        hard_fail_reasons.append(f"correctness_weighted {correctness_weighted} < {min_correctness}")
    if completeness_100 < min_completeness:
        hard_fail_reasons.append(f"completeness {completeness_100} < {min_completeness}")

    uniq_fails = [cs["criterion_index"] for cs in criterion_scores if "unique" in cs["failed_checks"]]
    if len(uniq_fails) >= 2:
        hard_fail_reasons.append(f"duplicate criteria failed unique (C{',C'.join(map(str, uniq_fails))})")

    for cs in criterion_scores:
        crit_fails = cs["failed_checks"]
        pts = cs["a_points"]
        # Any criterion must pass correct/fair; >=10pt fails on >=2 total fails, <10pt on >=3 fails.
        # (Single-check anti_hacking still docks score/correctness and triggers multi-fail if paired with another flaw.)
        max_fails = 2 if pts >= 10 else 3
        hit_crit = [f for f in ("correct", "fair") if f in crit_fails]
        if hit_crit:
            hard_fail_reasons.append(f"C{cs['criterion_index']} ({pts}pt) failed {','.join(hit_crit)}")
        if len(crit_fails) >= max_fails:
            hard_fail_reasons.append(f"C{cs['criterion_index']} ({pts}pt) failed {len(crit_fails)} checks ({','.join(crit_fails)})")

    passed = (score_100 >= pass_threshold) and (len(hard_fail_reasons) == 0)

    return {
        "passed": passed,
        "score_100": score_100,
        "correctness_weighted_100": correctness_weighted,
        "correctness_unweighted_100": correctness_unweighted,
        "completeness_100": completeness_100,
        "per_check_rates": per_check_rates,
        "criterion_scores": criterion_scores,
        "hard_fail_reasons": hard_fail_reasons,
        "num_criteria_audited": n_crits,
        "num_fatal_contradictions": len(comparison.fatal_contradictions),
        "num_design_divergences": len(comparison.design_divergences),
        "num_missing_checkpoints": len(missing_checkpoints),
        "missing_checkpoints": missing_checkpoints,
        "process_heavy_balance": comparison.process_heavy_balance.passed,
    }


def judge_rubric_deepseek(
    instruction_md: str,
    real_rubric_txt: str,
    synth_rubric_txt: str,
    dataset_profile: str | None = None,
    task_id: str | None = None,
    out_path: Path | str | None = None,
    max_retries: int = 4,
    client: ChatOpenAI | None = None,
) -> tuple[RubricComparison, dict]:
    """Judge a candidate rubric using LangChain `with_structured_output(RubricComparison)`."""
    if client is None:
        client = get_openrouter_client()

    structured_judge = client.with_structured_output(RubricComparison)
    messages = build_rubric_comparison_messages(
        instruction_md=instruction_md,
        real_rubric_txt=real_rubric_txt,
        synth_rubric_txt=synth_rubric_txt,
        task_id=task_id,
        dataset_profile=dataset_profile,
    )

    comparison: RubricComparison | None = None
    last_err: Exception | None = None
    for attempt in range(max_retries):
        try:
            comparison = structured_judge.invoke(messages)
            break
        except Exception as exc:
            last_err = exc
            if attempt < max_retries - 1:
                time.sleep(min(25.0, 2.0 ** (attempt + 1)))

    if comparison is None:
        raise RuntimeError(f"DeepSeek judge failed after {max_retries} attempts: {last_err}")

    score = score_rubric_comparison(comparison)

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
                    "comparison": comparison.model_dump(),
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    return comparison, score

