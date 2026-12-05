"""Validation helpers for parsed InfoDiff cascades."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .loaders.deephawkes_weibo import WeiboCascade


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    cascade_id: str
    code: str
    message: str


def validate_cascade(cascade: WeiboCascade) -> list[ValidationIssue]:
    """Report source-count discrepancies without modifying the cascade."""
    issues: list[ValidationIssue] = []
    if cascade.declared_retweet_count != cascade.path_entry_count:
        issues.append(
            ValidationIssue(
                cascade.cascade_id,
                "path_entry_count_mismatch",
                f"Declared source count is {cascade.declared_retweet_count}, but "
                f"{cascade.path_entry_count} whitespace-separated path entries "
                "were parsed (including root-only markers). Inspect the source "
                "record before deciding whether this is an error.",
            )
        )
    return issues


def validate_cascades(cascades: Iterable[WeiboCascade]) -> list[ValidationIssue]:
    """Validate an iterable of cascades and collect all reported issues."""
    issues: list[ValidationIssue] = []
    for cascade in cascades:
        issues.extend(validate_cascade(cascade))
    return issues
