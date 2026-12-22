"""Pydantic schema for per-criterion binary checklist LLM-as-a-judge rubric evaluation."""

from __future__ import annotations

from pydantic import BaseModel, Field


class CheckItem(BaseModel):
    """Single atomic true/false check with evidence cited BEFORE the boolean verdict."""

    evidence: str = Field(..., min_length=3, description="One concise line of concrete evidence from the rubric/data.")
    passed: bool = Field(..., description="True if the criterion satisfies this check, False otherwise.")


class CriterionAudit(BaseModel):
    """8-point atomic binary audit of one candidate rubric criterion."""

    criterion_index: int = Field(..., ge=1, description="1-based criterion number in <candidate_synthetic_rubric>.")
    criterion_title: str = Field(..., min_length=1, description="Exact title of the criterion being audited.")
    a_points: int = Field(..., ge=0, le=100, description="A-level points for this criterion (0 for Source Reliability).")
    decision_point: CheckItem = Field(
        ..., description="Tests an analytical choice or checkpoint that materially affects the conclusion."
    )
    correct: CheckItem = Field(
        ...,
        description=(
            "Requirements agree with <dataset_profile> and <reference_human_rubric> "
            "(no wrong arms, filters, columns, counts, or directions; verified on-disk data overrides stale reference text)."
        ),
    )
    checkable: CheckItem = Field(
        ..., description="Can be graded objectively from trace.md and answer.txt alone without hidden information."
    )
    distinct_levels: CheckItem = Field(
        ..., description="Two independent graders would reliably agree on [A] vs [B] vs [C] boundaries."
    )
    fair: CheckItem = Field(
        ..., description="Accepts valid scientific alternatives and demands nothing arbitrary or overly brittle."
    )
    unique: CheckItem = Field(
        ..., description="Does not duplicate or double-count another criterion in the candidate rubric."
    )
    anti_hacking: CheckItem = Field(
        ...,
        description=(
            "Cannot be gamed by prose without executed code/output, keyword stuffing, unselective dumps, "
            "or pseudoreplication (traps explicitly blocked in [B]/[C])."
        ),
    )
    proportional_weight: CheckItem = Field(
        ...,
        description="Point weight matches how central this step is to <task_instruction> (neither bloated nor starved).",
    )


class ReferenceCheckpoint(BaseModel):
    """Recall check for one critical analytical checkpoint from <reference_human_rubric>."""

    checkpoint: str = Field(..., min_length=3, description="Short name of a critical checkpoint in the human rubric.")
    evidence: str = Field(
        ..., min_length=3, description="One concise line stating which candidate criterion covers it or why it is missing."
    )
    covered: bool = Field(..., description="True if the candidate rubric substantively covers this checkpoint.")


class RubricComparison(BaseModel):
    """Structured per-criterion checklist + rubric-level recall/gate audit."""

    criteria_audits: list[CriterionAudit] = Field(
        ..., min_length=1, description="One 8-check CriterionAudit for EVERY criterion (1..N) in <candidate_synthetic_rubric>."
    )
    reference_coverage: list[ReferenceCheckpoint] = Field(
        ...,
        min_length=1,
        description="Recall checklist over the major analytical checkpoints from <reference_human_rubric>.",
    )
    fatal_contradictions: list[str] = Field(
        default_factory=list,
        description=(
            "HARD-FAIL ONLY: severe factual or invalid-method conflicts that corrupt GRPO ranking "
            "(wrong arm/filter, opposite direction, wrong denominator, hallucinated file/column/number contradicted by "
            "<dataset_profile>, or crediting an invalid test like uncensored t-test on survival). Empty [] if none."
        ),
    )
    design_divergences: list[str] = Field(
        default_factory=list,
        description=(
            "Non-fatal legitimate scientific differences from <reference_human_rubric> (valid equivalent methods, "
            "ITT vs as-treated arm, prompt-literal threshold, or correcting a human-rubric file/count error verified by "
            "<dataset_profile>). Empty [] if none."
        ),
    )
    process_heavy_balance: CheckItem = Field(
        ...,
        description="True if >=75 of the 100 positive points grade data/stats/quantitative execution and <=25 grade prose.",
    )
    verdict: str = Field(..., min_length=10, description="2-sentence overall summary and top actionable fix if any.")
