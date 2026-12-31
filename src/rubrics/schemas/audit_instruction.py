"""Pydantic schemas for the single-LLM BiomniBench-DA instruction judge (Experiment 3)."""

from __future__ import annotations

from pydantic import BaseModel, Field

INSTRUCTION_CHECK_FIELDS: tuple[str, ...] = (
    "zero_spoiler_leakage",
    "grounded_in_dataset_profile",
    "self_contained_unambiguous",
    "faithful_and_nontrivial",
    "fair_not_overprescribed",
    "requires_data_execution",
)


class InstructionChecks(BaseModel):
    """Six binary pass/fail quality gates for a candidate `instruction.md`."""

    zero_spoiler_leakage: bool = Field(
        ...,
        description=(
            "True if no paper conclusions, effect directions, winning hits, reported stats, "
            "or figure/table reproduction spoilers."
        ),
    )
    grounded_in_dataset_profile: bool = Field(
        ...,
        description=(
            "True if solvable from mounted files and schema/column/category/design statements "
            "are consistent with dataset_profile.txt and paper."
        ),
    )
    self_contained_unambiguous: bool = Field(
        ...,
        description=(
            "True if a paper-blind bioinformatician can understand the question, cohort/comparison, "
            "and deliverable without unstated paper rules."
        ),
    )
    faithful_and_nontrivial: bool = Field(
        ...,
        description=(
            "True if a substantive multi-step analysis from the paper "
            "(not a trivial lookup or unfocused exploratory prompt)."
        ),
    )
    fair_not_overprescribed: bool = Field(
        ...,
        description="True if open-ended without locking into a rigid single-tool/hyperparameter recipe.",
    )
    requires_data_execution: bool = Field(
        ...,
        description="True if answering requires executing code on the mounted files.",
    )


class InstructionAudit(BaseModel):
    """Structured output returned by the single-LLM BiomniBench-DA instruction judge."""

    checks: InstructionChecks
    fatal_issues: list[str] = Field(
        default_factory=list,
        description="Concise issue for each failed check; empty if all pass.",
    )

    @property
    def failed_checks(self) -> list[str]:
        return [k for k in INSTRUCTION_CHECK_FIELDS if not getattr(self.checks, k)]

    @property
    def passed(self) -> bool:
        """Strict gate: any single `False` rejects the entire `instruction.md`."""
        return len(self.failed_checks) == 0
