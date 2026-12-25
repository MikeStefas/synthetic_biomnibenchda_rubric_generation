"""Pure Pydantic schemas for BiomniBench-DA rubrics."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Criterion(BaseModel):
    """One positive-weight analytical criterion (C is always 0 points)."""

    title: str = Field(..., min_length=1, description="Short specific criterion name.")
    description: str = Field(default="", description="1-2 sentences on what this step evaluates.")
    a_points: int = Field(..., gt=0, le=100, description="Full-credit points for level A.")
    b_points: int = Field(..., gt=0, lt=100, description="Partial-credit points for level B (~50% of A).")
    level_a: str = Field(..., min_length=1, description="Gold-standard requirements + valid alternative paths.")
    level_b: str = Field(..., min_length=1, description="Partial credit: right intent with minor omission/error.")
    level_c: str = Field(..., min_length=1, description="Zero credit: skipped, invalid method, or wrong direction.")


class SourceReliability(BaseModel):
    """Final penalty criterion (always A=0, B=-5, C=-10)."""

    description: str = Field(
        default=(
            "Evaluates whether the agent grounds its values, identifiers, and biological / clinical "
            "interpretations in identifiable sources, the provided data files, named public databases, "
            "or real peer-reviewed references, rather than asserting facts from memory without source."
        ),
    )
    level_a: str = Field(..., min_length=1, description="All numbers traceable to data files; checkable citations.")
    level_b: str = Field(..., min_length=1, description="Mostly traceable, but some unsourced/vague claims.")
    level_c: str = Field(..., min_length=1, description="Unsourced claims or hallucinated stats/labels/citations.")


class Rubric(BaseModel):
    """Structured BiomniBench-DA rubric (5-10 total criteria, 100 positive points + Source Reliability)."""

    title: str = Field(..., min_length=1, description="Clear descriptive rubric title.")
    notes: str = Field(default="", description="Gold-standard workflow summary, valid alternatives, and key anchors.")
    criteria: list[Criterion] = Field(..., description="4-9 positive criteria whose a_points sum to 100.")
    source_reliability: SourceReliability
