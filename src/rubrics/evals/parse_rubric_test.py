"""Standalone rubric validation functions."""

from __future__ import annotations

from rubrics.schemas import Criterion, Rubric


def check_criteria_count(rubric: Rubric) -> list[str]:
    """Verify positive criteria count is 4..9 (5..10 total including Source Reliability)."""
    n = len(rubric.criteria)
    if not (4 <= n <= 9):
        return [f"Expected 4..9 positive criteria (5..10 total), got {n}."]
    return []


def check_criterion_points(criterion: Criterion, index: int | None = None) -> list[str]:
    """Verify a single criterion has a_points > b_points > 0."""
    prefix = f"Criterion {index}" if index is not None else f"Criterion '{criterion.title}'"
    errors: list[str] = []
    if criterion.a_points <= 0:
        errors.append(f"{prefix}: a_points ({criterion.a_points}) must be > 0.")
    if criterion.b_points <= 0:
        errors.append(f"{prefix}: b_points ({criterion.b_points}) must be > 0.")
    if criterion.b_points >= criterion.a_points:
        errors.append(f"{prefix}: b_points ({criterion.b_points}) must be < a_points ({criterion.a_points}).")
    return errors


def check_total_points(rubric: Rubric) -> list[str]:
    """Verify positive criteria a_points sum to exactly 100."""
    total = sum(c.a_points for c in rubric.criteria)
    if total != 100:
        return [f"Positive criteria a_points must sum to 100, got {total}."]
    return []


def validate_rubric(rubric: Rubric) -> list[str]:
    """Run all rubric checks and return a list of error strings (empty = valid)."""
    errors: list[str] = []
    errors.extend(check_criteria_count(rubric))
    for idx, c in enumerate(rubric.criteria, start=1):
        errors.extend(check_criterion_points(c, index=idx))
    errors.extend(check_total_points(rubric))
    return errors
