"""Pydantic schemas for the decoupled 2-Auditor reference-free rubric judge (Quality + Science)."""

from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, Field


class ReferenceCheckpoint(BaseModel):
    """Completeness check for one essential analytical checkpoint required by `<task_instruction>` and `<dataset_profile>`."""

    checkpoint: str = Field(..., min_length=3, description="Short name of an essential analytical checkpoint, safeguard, or deliverable.")
    evidence: str = Field(
        ..., min_length=3, description="One concise line stating which candidate criterion covers it or why it is missing."
    )
    covered: bool = Field(..., description="True if the candidate rubric substantively covers this checkpoint.")


class CheckCriterion(BaseModel):
    """Single atomic true/false check on one scored rubric criterion (evidence BEFORE boolean)."""

    evidence: str = Field(..., min_length=3, description="One concise line of concrete evidence from the rubric.")
    passed: bool = Field(..., description="True if the criterion satisfies this check, False otherwise.")


class NotesQualityAudit(BaseModel):
    """Audit of the unscored `Notes:` grader preamble (NOT a scored criterion).

    A `Notes:` preamble is a brief (2-4 sentence) high-level overview giving a downstream grader
    global framing and allowed conventions. It carries 0 direct points and has no [A]/[B]/[C] tiers,
    so NEVER judge it with criterion rules (like distinct_levels) or fail it for being brief.
    """

    present: bool = Field(..., description="True if <rubric_notes> has a Notes section, False if NONE.")
    consistent_with_criteria: bool = Field(
        ...,
        description="True unless Notes directly contradicts a tool, scope, or deliverable rule in Criterion 1..N (True if absent).",
    )
    no_unfair_or_uncheckable_rules: bool = Field(
        ...,
        description="True unless Notes sneaks in an off-topic external requirement, arbitrary tool ban, unverifiable constraint, or prose-only override (True if absent).",
    )
    evidence: str = Field(..., min_length=3, description="Concise evidence on the Notes preamble's alignment with Criterion 1..N.")
    passed: bool = Field(
        ...,
        description="True if the Notes preamble is acceptable (True when absent or concise/clean; False ONLY on a clear contradiction or unfair/uncheckable override).",
    )


class NotesScienceAudit(BaseModel):
    """Scientific & data-grounding audit of the unscored `Notes:` grader preamble (NOT a scored criterion).

    `Notes:` is a short high-level summary of the expected workflow for the downstream grader.
    It is NOT expected to list every column, cutoff, or safeguard from Criterion 1..N — judge it
    ONLY for active fatal scientific/math/schema/direction errors or direct contradictions with Criterion 1..N.
    """

    present: bool = Field(..., description="True if <rubric_notes> has a Notes section, False if NONE.")
    evidence: str = Field(
        ...,
        min_length=3,
        description="Concise scientific verification of the Notes preamble against <dataset_profile>, <task_instruction>, and Criterion 1..N.",
    )
    passed: bool = Field(
        ...,
        description="True if the Notes preamble has no fatal scientific/math/schema/direction error and does not contradict Criterion 1..N (never False merely for brevity; True if absent).",
    )


class QualityCriterionAudit(BaseModel):
    criterion_index: int = Field(..., ge=1)
    criterion_title: str = Field(..., min_length=1)
    a_points: int = Field(..., ge=0, le=100)
    decision_point: CheckCriterion
    checkable: CheckCriterion
    distinct_levels: CheckCriterion
    fair: CheckCriterion
    unique: CheckCriterion
    anti_hacking: CheckCriterion
    proportional_weight: CheckCriterion


class QualityAudit(BaseModel):
    criteria_audits: list[QualityCriterionAudit] = Field(..., min_length=1)
    process_heavy_balance: CheckCriterion
    notes_audit: NotesQualityAudit
    verdict: str = Field(..., min_length=10)


class ScienceIssue(BaseModel):
    criterion_ref: str = Field(..., min_length=1)
    evidence: str = Field(..., min_length=5)
    severity: Literal["fatal", "minor"]


class ScienceAudit(BaseModel):
    required_checkpoints: list[ReferenceCheckpoint] = Field(..., min_length=3)
    method_and_math_issues: list[ScienceIssue] = Field(default_factory=list)
    data_grounding_issues: list[ScienceIssue] = Field(default_factory=list)
    omitted_critical_steps: list[ScienceIssue] = Field(default_factory=list)
    notes_science_audit: NotesScienceAudit
    verdict: str = Field(..., min_length=10)
