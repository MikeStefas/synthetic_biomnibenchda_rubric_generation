"""Pydantic schemas for the decoupled 2-Auditor reference-free rubric judge (Quality + Science)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from rubrics.schemas.rubric_comparison import CheckItem, ReferenceCheckpoint


class QualityCriterionAudit(BaseModel):
    """7-point rubric-engineering & fairness audit of one criterion (no scientific/data correctness check)."""

    criterion_index: int = Field(..., ge=1)
    criterion_title: str = Field(..., min_length=1)
    a_points: int = Field(..., ge=0, le=100)
    decision_point: CheckItem = Field(
        ..., description="Tests an analytical choice, quantitative checkpoint, or study-specific synthesis (not pure style/intro)."
    )
    checkable: CheckItem = Field(
        ..., description="Gradable objectively from trace.md and answer.txt alone (no hidden files, console warnings, or binary .pkl/.rds checks)."
    )
    distinct_levels: CheckItem = Field(
        ..., description="Concrete, non-overlapping [A]/[B]/[C] boundaries where two graders would agree."
    )
    fair: CheckItem = Field(
        ...,
        description=(
            "Balanced fairness: True for concrete valid methods answering an open-ended task; False ONLY for genuinely off-topic "
            "unasked follow-ups (external DBs, unasked pathway enrichment), penalizing valid equivalent tools/methods, forcing BOTH of two "
            "equivalent paradigms, brittle ID memorization, or self-contradiction."
        ),
    )
    unique: CheckItem = Field(..., description="Does not duplicate or double-count another criterion.")
    anti_hacking: CheckItem = Field(
        ..., description="Cannot be passed by prose without executed numbers/output, keyword dumps, or pseudoreplication."
    )
    proportional_weight: CheckItem = Field(
        ..., description="a_points match centrality to <task_instruction> (False for >=12pt off-topic follow-up; Source Reliability True iff A=0 B=-5 C=-10)."
    )


class QualityAudit(BaseModel):
    """Auditor A: Balanced GRPO rubric-engineering & reward-hacking audit."""

    criteria_audits: list[QualityCriterionAudit] = Field(..., min_length=1)
    process_heavy_balance: CheckItem = Field(
        ...,
        description="Show exact arithmetic in evidence. True ONLY if >=65 of 100 positive points grade execution/quantitative work and <=35 grade pure prose.",
    )
    verdict: str = Field(..., min_length=10)


class ScienceIssue(BaseModel):
    """One concrete scientific, mathematical, or data-grounding defect found by the adversarial red-teamer."""

    criterion_ref: str = Field(..., min_length=1, description="Criterion number/title (e.g., 'C2: NMF Clustering') or 'Rubric-wide'.")
    evidence: str = Field(..., min_length=5, description="Exact quote or math/schema proof of the defect.")
    severity: Literal["fatal", "minor"] = Field(
        ...,
        description="'fatal' if it teaches wrong science/math/direction, penalizes a gold-standard method, or directly contradicts <dataset_profile>/<task_instruction>; 'minor' for small imprecision.",
    )


class ScienceAudit(BaseModel):
    """Auditor B: Adversarial science, math, data-grounding, and completeness red-team audit."""

    required_checkpoints: list[ReferenceCheckpoint] = Field(
        ...,
        min_length=5,
        description=(
            "5-8 granular, distinct analytical checkpoints directly required by <task_instruction> and <dataset_profile> "
            "(each distinct exclusion, filter, statistical test, correction, and quantitative deliverable — never merge "
            "multiple steps into one broad umbrella checkpoint). Do NOT include unasked <source_paper>-only covariates."
        ),
    )
    method_and_math_issues: list[ScienceIssue] = Field(
        default_factory=list,
        description="Invalid statistical methods, penalized gold-standard methods, inverted signs/directions/matrix roles (e.g. NMF W/H swap, logFC sign flip, sender->receiver swap), or statistical fallacies. Empty [] if none.",
    )
    data_grounding_issues: list[ScienceIssue] = Field(
        default_factory=list,
        description="Direct observed contradictions with <dataset_profile> or <task_instruction> (missing file/column, wrong column vs value, swapped clinical field meanings, wrong header/arm filter). Never derived dense-table arithmetic guesses. Empty [] if none.",
    )
    omitted_critical_steps: list[ScienceIssue] = Field(
        default_factory=list,
        description=(
            "Glaring, GRPO-corrupting omissions ONLY: (a) completely omitting an explicit exclusion/warning/deliverable "
            "directly stated in <task_instruction>, OR (b) omitting a non-negotiable core step (e.g., no multiple-testing "
            "correction across many features, no QC/normalization on raw counts, no censoring for survival, or dropping "
            "the core statistical filter/result extraction). Do NOT list minor I/O parsing or optional diagnostics. Empty [] if none."
        ),
    )
    verdict: str = Field(..., min_length=10)
