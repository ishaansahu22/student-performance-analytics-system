"""Grading calculations, policy helpers, and basic data-structure utilities."""

from __future__ import annotations

import heapq
from typing import Any

from flask import current_app

from config import Config
from services.exceptions import ValidationError


def get_pass_threshold() -> float:
    """Return the configured pass percentage threshold."""
    try:
        return float(current_app.config.get("PASS_PERCENTAGE", Config.PASS_PERCENTAGE))
    except RuntimeError:
        return Config.PASS_PERCENTAGE


def get_improvement_threshold() -> float:
    """Return the configured threshold below which students need improvement."""
    try:
        return float(current_app.config.get("IMPROVEMENT_THRESHOLD", Config.IMPROVEMENT_THRESHOLD))
    except RuntimeError:
        return Config.IMPROVEMENT_THRESHOLD


def get_grade_scale() -> list[tuple[float, str]]:
    """Return the configured descending `(min_percentage, grade)` list."""
    try:
        return list(current_app.config.get("GRADE_SCALE", Config.GRADE_SCALE))
    except RuntimeError:
        return list(Config.GRADE_SCALE)


def calculate_percentage(marks_obtained: float, max_marks: float = 100.0) -> float:
    """Calculate percentage rounded to 2 decimal places."""
    if max_marks <= 0:
        raise ValidationError("Maximum marks must be greater than 0.")
    if marks_obtained < 0 or marks_obtained > max_marks:
        raise ValidationError("Marks obtained must be between 0 and maximum marks.")
    return round((marks_obtained * 100.0) / max_marks, 2)


def assign_grade(percentage: float, grade_scale: list[tuple[float, str]] | None = None) -> str:
    """Map a percentage score to a letter grade using the configured grading scale."""
    scale = grade_scale or get_grade_scale()
    for min_score, letter in scale:
        if percentage >= min_score:
            return letter
    return "F"


def determine_pass_status(percentage: float, pass_threshold: float | None = None) -> str:
    """Return 'Pass' if percentage meets the pass threshold, otherwise 'Fail'."""
    threshold = get_pass_threshold() if pass_threshold is None else pass_threshold
    return "Pass" if percentage >= threshold else "Fail"


def enrich_mark_record(
    record: dict[str, Any],
    pass_threshold: float | None = None,
    grade_scale: list[tuple[float, str]] | None = None,
) -> dict[str, Any]:
    """Attach computed percentage, letter grade, and pass/fail status to a mark dict."""
    obtained = float(record["marks_obtained"])
    maximum = float(record["max_marks"])
    pct = calculate_percentage(obtained, maximum)
    enriched = dict(record)
    enriched["marks_obtained"] = round(obtained, 2)
    enriched["max_marks"] = round(maximum, 2)
    enriched["percentage"] = pct
    enriched["grade"] = assign_grade(pct, grade_scale=grade_scale)
    enriched["status"] = determine_pass_status(pct, pass_threshold=pass_threshold)
    return enriched


def get_grading_policy() -> dict[str, Any]:
    """Return the active grading scale and pass/improvement thresholds."""
    return {
        "pass_percentage": get_pass_threshold(),
        "improvement_threshold": get_improvement_threshold(),
        "scale": [
            {"min_percentage": min_pct, "grade": grade}
            for min_pct, grade in get_grade_scale()
        ],
    }


def group_marks_by_student(mark_rows: list[dict[str, Any]]) -> dict[int, list[dict[str, Any]]]:
    """Group mark rows by `student_id` in O(n) using a hash map (dictionary)."""
    grouped: dict[int, list[dict[str, Any]]] = {}
    for row in mark_rows:
        sid = int(row["student_id"])
        grouped.setdefault(sid, []).append(enrich_mark_record(row))
    return grouped


def rank_top_k_students(student_summaries: list[dict[str, Any]], k: int = 5) -> list[dict[str, Any]]:
    """Select top-k students by average_percentage using a heap in O(n log k)."""
    if k <= 0:
        return []
    eligible = [s for s in student_summaries if int(s.get("courses_taken", 0)) > 0]
    return heapq.nlargest(
        k,
        eligible,
        key=lambda item: (float(item.get("average_percentage", 0.0)), int(item.get("courses_taken", 0))),
    )
