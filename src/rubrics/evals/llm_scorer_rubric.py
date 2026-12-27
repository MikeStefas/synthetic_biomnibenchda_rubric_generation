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
from rubrics.prompts.rubric_judge_dual_prompt import (
    build_quality_audit_messages,
    build_science_audit_messages,
)
from rubrics.prompts.rubric_judge_prompt import build_rubric_comparison_messages
from rubrics.prompts.rubric_judge_ref_free_prompt import build_ref_free_audit_messages
from rubrics.schemas.dual_audit import QualityAudit, ScienceAudit
from rubrics.schemas.rubric_audit import RefFreeRubricAudit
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
    min_correctness: float = 85.0,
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


def score_ref_free_audit(
    audit: RefFreeRubricAudit,
    pass_threshold: float = 90.0,
    min_correctness: float = 85.0,
    min_completeness: float = 85.0,
    correctness_weight: float = 0.6,
) -> dict:
    """Reuse `score_rubric_comparison()` directly on a reference-free `RefFreeRubricAudit`."""
    adapted = RubricComparison(
        criteria_audits=audit.criteria_audits,
        reference_coverage=audit.required_checkpoints,
        fatal_contradictions=audit.fatal_contradictions,
        design_divergences=[],
        process_heavy_balance=audit.process_heavy_balance,
        verdict=audit.verdict,
    )
    return score_rubric_comparison(
        adapted,
        pass_threshold=pass_threshold,
        min_correctness=min_correctness,
        min_completeness=min_completeness,
        correctness_weight=correctness_weight,
    )


def judge_rubric_ref_free_deepseek(
    instruction_md: str,
    candidate_rubric_txt: str,
    dataset_profile: str | None = None,
    source_paper_txt: str | None = None,
    task_id: str | None = None,
    out_path: Path | str | None = None,
    max_retries: int = 4,
    client: ChatOpenAI | None = None,
) -> tuple[RefFreeRubricAudit, dict, dict]:
    """Audit a candidate rubric with NO reference rubric; returns `(audit, score, usage)`."""
    if client is None:
        client = get_openrouter_client()

    structured_judge = client.with_structured_output(RefFreeRubricAudit, include_raw=True)
    messages = build_ref_free_audit_messages(
        instruction_md=instruction_md,
        candidate_rubric_txt=candidate_rubric_txt,
        task_id=task_id,
        dataset_profile=dataset_profile,
        source_paper_txt=source_paper_txt,
    )

    audit: RefFreeRubricAudit | None = None
    usage: dict = {}
    last_err: Exception | None = None
    for attempt in range(max_retries):
        try:
            res = structured_judge.invoke(messages)
            if res.get("parsing_error") is not None or res.get("parsed") is None:
                raise RuntimeError(f"Structured output parse failed: {res.get('parsing_error')}")
            audit = res["parsed"]
            raw_msg = res.get("raw")
            um = getattr(raw_msg, "usage_metadata", None) or {}
            usage = {
                "input_tokens": int(um.get("input_tokens", 0)),
                "output_tokens": int(um.get("output_tokens", 0)),
                "total_tokens": int(um.get("total_tokens", 0)),
            }
            break
        except Exception as exc:
            last_err = exc
            if attempt < max_retries - 1:
                time.sleep(min(25.0, 2.0 ** (attempt + 1)))

    if audit is None:
        raise RuntimeError(f"Reference-free DeepSeek judge failed after {max_retries} attempts: {last_err}")

    score = score_ref_free_audit(audit)

    if out_path is not None:
        out_file = Path(out_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(
            json.dumps(
                {
                    "task_id": task_id,
                    "judge_mode": "reference_free",
                    "judge_model": DEFAULT_JUDGE_MODEL,
                    "judge_provider": DEFAULT_JUDGE_PROVIDER,
                    "usage": usage,
                    "score": score,
                    "audit": audit.model_dump(),
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    return audit, score, usage


QUALITY_CHECK_FIELDS: tuple[str, ...] = (
    "decision_point",
    "checkable",
    "distinct_levels",
    "fair",
    "unique",
    "anti_hacking",
    "proportional_weight",
)


def score_dual_audit(
    quality: QualityAudit,
    science: ScienceAudit | None,
    min_quality: float = 85.0,
    min_completeness: float = 85.0,
    pass_threshold: float = 99.0,
    quality_weight: float = 0.6,
) -> dict:
    """Deterministic scorer combining Auditor A (Quality) and optional Auditor B (Adversarial Science)."""
    audits = quality.criteria_audits
    n_crits = len(audits)
    per_check_hits = {f: 0 for f in QUALITY_CHECK_FIELDS}
    criterion_scores: list[dict] = []
    w_num = 0.0
    w_den = 0.0

    for ca in audits:
        failed = []
        passed_here = 0
        for fn in QUALITY_CHECK_FIELDS:
            if getattr(ca, fn).passed:
                per_check_hits[fn] += 1
                passed_here += 1
            else:
                failed.append(fn)
        frac = passed_here / len(QUALITY_CHECK_FIELDS)
        w = float(ca.a_points) if ca.a_points > 0 else 10.0
        w_num += w * frac
        w_den += w
        criterion_scores.append(
            {
                "criterion_index": ca.criterion_index,
                "criterion_title": ca.criterion_title,
                "a_points": ca.a_points,
                "score_100": round(frac * 100.0, 1),
                "failed_checks": failed,
            }
        )

    quality_weighted = round((w_num / w_den) * 100.0, 1) if w_den else 0.0
    per_check_rates = {
        f: round((per_check_hits[f] / n_crits) * 100.0, 1) if n_crits else 0.0 for f in QUALITY_CHECK_FIELDS
    }

    # Auditor A hard-fail reasons
    quality_fails: list[str] = []
    if not quality.process_heavy_balance.passed:
        quality_fails.append("process_heavy_balance failed (<65 execution/quantitative pts or >35 pure prose)")
    if quality_weighted < min_quality:
        quality_fails.append(f"quality_weighted {quality_weighted} < {min_quality}")
    uniq_fails = [cs["criterion_index"] for cs in criterion_scores if "unique" in cs["failed_checks"]]
    if len(uniq_fails) >= 2:
        quality_fails.append(f"duplicate criteria failed unique (C{',C'.join(map(str, uniq_fails))})")
    for cs in criterion_scores:
        cf = cs["failed_checks"]
        pts = cs["a_points"]
        if "fair" in cf:
            quality_fails.append(f"C{cs['criterion_index']} ({pts}pt) failed fair")
        max_f = 2 if pts >= 10 else 3
        if len(cf) >= max_f:
            quality_fails.append(f"C{cs['criterion_index']} ({pts}pt) failed {len(cf)} checks ({','.join(cf)})")

    passed_quality = len(quality_fails) == 0

    if science is None:
        return {
            "passed": False,
            "passed_quality": passed_quality,
            "passed_science": None,
            "science_skipped": True,
            "score_100": quality_weighted,
            "quality_weighted_100": quality_weighted,
            "science_score_100": None,
            "per_check_rates": per_check_rates,
            "criterion_scores": criterion_scores,
            "quality_fail_reasons": quality_fails,
            "science_fail_reasons": [],
            "hard_fail_reasons": quality_fails,
            "num_fatal_method": 0,
            "num_fatal_data": 0,
            "num_fatal_omissions": 0,
            "num_minor_science": 0,
            "process_heavy_balance": quality.process_heavy_balance.passed,
        }

    # Auditor B completeness + fatal science/data/omission issues
    cps = science.required_checkpoints
    cov = sum(1 for cp in cps if cp.covered)
    completeness = round((cov / len(cps)) * 100.0, 1) if cps else 0.0

    fatal_method = [x for x in science.method_and_math_issues if x.severity == "fatal"]
    fatal_data = [x for x in science.data_grounding_issues if x.severity == "fatal"]
    fatal_omissions = [x for x in science.omitted_critical_steps if x.severity == "fatal"]
    minor_count = (
        sum(1 for x in science.method_and_math_issues if x.severity == "minor")
        + sum(1 for x in science.data_grounding_issues if x.severity == "minor")
        + sum(1 for x in science.omitted_critical_steps if x.severity == "minor")
    )
    science_fails: list[str] = []
    if completeness < min_completeness:
        science_fails.append(f"completeness {completeness} < {min_completeness}")
    if fatal_method:
        science_fails.append(f"{len(fatal_method)} fatal method/math issue(s)")
    if fatal_data:
        science_fails.append(f"{len(fatal_data)} fatal data-grounding issue(s)")
    if fatal_omissions:
        science_fails.append(f"{len(fatal_omissions)} fatal omitted critical step(s)")

    # Science subscore: completeness minus 35 per fatal issue, minus 3 per minor note (floored at 0)
    science_score = max(0.0, round(completeness - 35.0 * (len(fatal_method) + len(fatal_data) + len(fatal_omissions)) - 3.0 * minor_count, 1))
    score_100 = round(quality_weight * quality_weighted + (1.0 - quality_weight) * science_score, 1)
    hard_fail_reasons = [*quality_fails, *science_fails]
    passed_science = len(science_fails) == 0
    passed = (score_100 >= pass_threshold) and passed_quality and passed_science

    return {
        "passed": passed,
        "passed_quality": passed_quality,
        "passed_science": passed_science,
        "science_skipped": False,
        "score_100": score_100,
        "quality_weighted_100": quality_weighted,
        "science_score_100": science_score,
        "completeness_100": completeness,
        "checkpoints_covered": cov,
        "checkpoints_total": len(cps),
        "per_check_rates": per_check_rates,
        "criterion_scores": criterion_scores,
        "quality_fail_reasons": quality_fails,
        "science_fail_reasons": science_fails,
        "hard_fail_reasons": hard_fail_reasons,
        "num_fatal_method": len(fatal_method),
        "num_fatal_data": len(fatal_data),
        "num_fatal_omissions": len(fatal_omissions),
        "num_minor_science": minor_count,
        "process_heavy_balance": quality.process_heavy_balance.passed,
    }


def _invoke_structured(client: ChatOpenAI, schema_cls, messages: list[dict[str, str]], max_retries: int = 3):
    runner = client.with_structured_output(schema_cls, include_raw=True)
    last_err: Exception | None = None
    for attempt in range(max_retries):
        try:
            res = runner.invoke(messages)
            if res.get("parsing_error") is not None or res.get("parsed") is None:
                raise RuntimeError(f"Structured output parse failed: {res.get('parsing_error')}")
            raw_msg = res.get("raw")
            um = getattr(raw_msg, "usage_metadata", None) or {}
            usage = {
                "input_tokens": int(um.get("input_tokens", 0)),
                "output_tokens": int(um.get("output_tokens", 0)),
                "total_tokens": int(um.get("total_tokens", 0)),
            }
            return res["parsed"], usage
        except Exception as exc:
            last_err = exc
            if attempt < max_retries - 1:
                time.sleep(min(20.0, 2.0 ** (attempt + 1)))
    raise RuntimeError(f"{schema_cls.__name__} failed after {max_retries} attempts: {last_err}")


def judge_rubric_dual_deepseek(
    instruction_md: str,
    candidate_rubric_txt: str,
    dataset_profile: str | None = None,
    source_paper_txt: str | None = None,
    task_id: str | None = None,
    out_path: Path | str | None = None,
    max_retries: int = 3,
    short_circuit: bool = False,
    quality_effort: str = "low",
    science_effort: str = "medium",
    client: ChatOpenAI | None = None,
) -> tuple[QualityAudit, ScienceAudit | None, dict, dict]:
    """Run decoupled Auditor A (Quality) -> Auditor B (Adversarial Science) with NO reference rubric."""
    q_client = client if client is not None else get_openrouter_client(effort=quality_effort)
    s_client = client if client is not None else get_openrouter_client(effort=science_effort)

    q_msgs = build_quality_audit_messages(
        instruction_md=instruction_md,
        candidate_rubric_txt=candidate_rubric_txt,
        task_id=task_id,
        dataset_profile=dataset_profile,
    )
    quality, q_usage = _invoke_structured(q_client, QualityAudit, q_msgs, max_retries=max_retries)

    # Cascade: skip Auditor B if Auditor A already hard-failed
    q_only_score = score_dual_audit(quality, None)
    science: ScienceAudit | None = None
    s_usage = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    if not (short_circuit and not q_only_score["passed_quality"]):
        s_msgs = build_science_audit_messages(
            instruction_md=instruction_md,
            candidate_rubric_txt=candidate_rubric_txt,
            task_id=task_id,
            dataset_profile=dataset_profile,
            source_paper_txt=source_paper_txt,
        )
        science, s_usage = _invoke_structured(s_client, ScienceAudit, s_msgs, max_retries=max_retries)

    score = score_dual_audit(quality, science)
    usage = {
        "quality": q_usage,
        "science": s_usage,
        "input_tokens": q_usage["input_tokens"] + s_usage["input_tokens"],
        "output_tokens": q_usage["output_tokens"] + s_usage["output_tokens"],
        "total_tokens": q_usage["total_tokens"] + s_usage["total_tokens"],
    }

    if out_path is not None:
        out_file = Path(out_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(
            json.dumps(
                {
                    "task_id": task_id,
                    "judge_mode": "reference_free_dual",
                    "judge_model": DEFAULT_JUDGE_MODEL,
                    "judge_provider": DEFAULT_JUDGE_PROVIDER,
                    "usage": usage,
                    "score": score,
                    "quality_audit": quality.model_dump(),
                    "science_audit": science.model_dump() if science is not None else None,
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    return quality, science, score, usage

