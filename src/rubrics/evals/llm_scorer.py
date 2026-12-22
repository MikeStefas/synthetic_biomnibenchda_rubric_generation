"""Deterministic Python scorer for per-criterion binary-checklist RubricComparison outputs."""

from __future__ import annotations

from rubrics.models.rubric_comparison import RubricComparison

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
    pass_threshold: float = 75.0,
    precision_weight: float = 0.6,
) -> dict:
    """Compute deterministic 0-100 precision, recall, combined score, and hard-fail gate."""
    audits = comparison.criteria_audits
    n_crits = len(audits)

    # Per-check pass rates across criteria & point-weighted criterion precision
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

    precision_unweighted = round((total_passed_checks / total_checks) * 100.0, 1) if total_checks else 0.0
    precision_weighted = round((weighted_num / weighted_den) * 100.0, 1) if weighted_den else 0.0
    per_check_rates = {
        f: round((per_check_hits[f] / n_crits) * 100.0, 1) if n_crits else 0.0 for f in CHECK_FIELDS
    }

    # Reference checkpoint recall
    ref_cov = comparison.reference_coverage
    covered_count = sum(1 for r in ref_cov if r.covered)
    recall_100 = round((covered_count / len(ref_cov)) * 100.0, 1) if ref_cov else 100.0
    missing_checkpoints = [r.checkpoint for r in ref_cov if not r.covered]

    # Combined 0-100 score
    recall_weight = 1.0 - precision_weight
    score_100 = round(precision_weight * precision_weighted + recall_weight * recall_100, 1)

    # Hard-fail gates
    hard_fail_reasons: list[str] = []
    if comparison.fatal_contradictions:
        hard_fail_reasons.append(f"{len(comparison.fatal_contradictions)} fatal contradiction(s)")
    if not comparison.process_heavy_balance.passed:
        hard_fail_reasons.append("process_heavy_balance failed")

    passed = (score_100 >= pass_threshold) and (len(hard_fail_reasons) == 0)

    return {
        "passed": passed,
        "score_100": score_100,
        "precision_weighted_100": precision_weighted,
        "precision_unweighted_100": precision_unweighted,
        "recall_100": recall_100,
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
