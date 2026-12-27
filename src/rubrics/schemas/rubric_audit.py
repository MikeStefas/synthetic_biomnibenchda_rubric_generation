"""Pydantic schema for reference-free per-criterion binary checklist rubric auditing."""

from __future__ import annotations

from pydantic import BaseModel, Field

from rubrics.schemas.rubric_comparison import CheckItem, CriterionAudit, ReferenceCheckpoint


class RefFreeRubricAudit(BaseModel):
    """Structured reference-free audit: 8 checks per criterion + derived required checkpoints + hard-fail gates."""

    criteria_audits: list[CriterionAudit] = Field(
        ...,
        min_length=1,
        description="One 8-check CriterionAudit for EVERY criterion (1..N) in <candidate_rubric>.",
    )
    required_checkpoints: list[ReferenceCheckpoint] = Field(
        ...,
        min_length=1,
        description=(
            "Completeness checklist over the 5-9 essential analytical checkpoints derived directly from "
            "<task_instruction>, <dataset_profile>, and core biostatistics hygiene (do NOT invent unasked follow-up analyses). "
            "Set covered=True if the candidate rubric substantively credits that checkpoint in [A]."
        ),
    )
    fatal_contradictions: list[str] = Field(
        default_factory=list,
        description=(
            "HARD-FAIL ONLY: severe factual, cohort, or invalid-method flaws that corrupt GRPO ranking "
            "(wrong arm/filter/denominator, opposite direction, hallucinated file/column/value/count contradicted by "
            "<dataset_profile>, or crediting an invalid statistical method such as uncensored t-test on survival, "
            "unpaired test on paired subjects, raw unnormalized counts for clustering/DE, or single-cell pseudoreplication). "
            "Empty [] if none."
        ),
    )
    process_heavy_balance: CheckItem = Field(
        ...,
        description=(
            "Show exact arithmetic in evidence. True ONLY if >=65 of the 100 positive points grade "
            "data/stats/quantitative execution (including computed quantitative direct-answer criteria) "
            "and <=35 grade pure prose (narrative interpretation, limitations, generic framing, formatting)."
        ),
    )
    verdict: str = Field(..., min_length=10, description="2-sentence overall summary and top actionable fix if any.")
