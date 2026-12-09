"""Marks management CRUD, validation, and grade enrichment."""

from __future__ import annotations

import datetime
from typing import Any

import db
from services.course_service import get_course_by_id
from services.exceptions import ConflictError, NotFoundError, ValidationError
from services.grading_service import enrich_mark_record
from services.student_service import get_student_by_id


def validate_marks_payload(data: dict[str, Any] | None, is_update: bool = False) -> dict[str, Any]:
    """Validate marks submission payload for create or update operations."""
    if not isinstance(data, dict):
        raise ValidationError("Request body must be a JSON object.")

    result: dict[str, Any] = {}
    if not is_update:
        try:
            result["student_id"] = int(data.get("student_id"))
            result["course_id"] = int(data.get("course_id"))
        except (TypeError, ValueError) as exc:
            raise ValidationError("Valid numeric student_id and course_id are required.") from exc

    try:
        marks_obtained = float(data.get("marks_obtained"))
    except (TypeError, ValueError) as exc:
        raise ValidationError("Marks obtained must be a valid number.") from exc

    raw_max = data.get("max_marks", 100.0)
    try:
        max_marks = float(raw_max)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Maximum marks must be a valid number.") from exc

    if max_marks <= 0 or max_marks > 1000:
        raise ValidationError("Maximum marks must be greater than 0 and at most 1000.")
    if marks_obtained < 0 or marks_obtained > max_marks:
        raise ValidationError(f"Marks obtained must be between 0 and {max_marks}.")

    raw_date = str(data.get("exam_date") or datetime.date.today().isoformat()).strip()
    try:
        parsed_date = datetime.date.fromisoformat(raw_date)
    except ValueError as exc:
        raise ValidationError("Exam date must be in YYYY-MM-DD format.") from exc

    result["marks_obtained"] = round(marks_obtained, 2)
    result["max_marks"] = round(max_marks, 2)
    result["exam_date"] = parsed_date.isoformat()
    return result


def list_marks(
    student_id: int | None = None,
    course_id: int | None = None,
    search: str = "",
) -> list[dict[str, Any]]:
    """List marks joined with student and course details, enriched with percentage/grade/status."""
    conditions: list[str] = []
    params: list[Any] = []

    if student_id is not None:
        conditions.append("m.student_id = %s")
        params.append(student_id)

    if course_id is not None:
        conditions.append("m.course_id = %s")
        params.append(course_id)

    cleaned_search = search.strip()
    if cleaned_search:
        like_term = f"%{cleaned_search}%"
        conditions.append(
            "(s.full_name LIKE %s OR s.roll_number LIKE %s OR c.course_code LIKE %s OR c.course_name LIKE %s)"
        )
        params.extend([like_term, like_term, like_term, like_term])

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    sql = f"""
        SELECT
            m.mark_id,
            m.student_id,
            s.roll_number,
            s.full_name AS student_name,
            s.department,
            s.semester,
            m.course_id,
            c.course_code,
            c.course_name,
            c.credits,
            m.marks_obtained,
            m.max_marks,
            m.exam_date
        FROM marks m
        INNER JOIN students s ON m.student_id = s.student_id
        INNER JOIN courses c  ON m.course_id = c.course_id
        {where_clause}
        ORDER BY m.exam_date DESC, m.mark_id DESC
    """
    rows = db.fetch_all(sql, tuple(params))
    return [enrich_mark_record(row) for row in rows]


def get_mark_by_id(mark_id: int) -> dict[str, Any]:
    """Fetch a single mark record with student and course metadata."""
    sql = """
        SELECT
            m.mark_id,
            m.student_id,
            s.roll_number,
            s.full_name AS student_name,
            s.department,
            s.semester,
            m.course_id,
            c.course_code,
            c.course_name,
            c.credits,
            m.marks_obtained,
            m.max_marks,
            m.exam_date
        FROM marks m
        INNER JOIN students s ON m.student_id = s.student_id
        INNER JOIN courses c  ON m.course_id = c.course_id
        WHERE m.mark_id = %s
    """
    row = db.fetch_one(sql, (mark_id,))
    if row is None:
        raise NotFoundError(f"Mark record with ID {mark_id} was not found.")
    return enrich_mark_record(row)


def create_mark(data: dict[str, Any] | None) -> dict[str, Any]:
    """Create a new student-course mark record."""
    cleaned = validate_marks_payload(data, is_update=False)
    get_student_by_id(cleaned["student_id"])
    get_course_by_id(cleaned["course_id"])

    sql = """
        INSERT INTO marks (student_id, course_id, marks_obtained, max_marks, exam_date)
        VALUES (%s, %s, %s, %s, %s)
    """
    try:
        new_id, _ = db.execute_write(
            sql,
            (
                cleaned["student_id"],
                cleaned["course_id"],
                cleaned["marks_obtained"],
                cleaned["max_marks"],
                cleaned["exam_date"],
            ),
        )
    except db.DatabaseError as exc:
        if exc.code == "duplicate":
            raise ConflictError(
                "Marks for this student in the selected course already exist. Update the existing record instead."
            ) from exc
        raise

    return get_mark_by_id(int(new_id))


def update_mark(mark_id: int, data: dict[str, Any] | None) -> dict[str, Any]:
    """Update marks_obtained, max_marks, and exam_date for an existing record."""
    get_mark_by_id(mark_id)
    cleaned = validate_marks_payload(data, is_update=True)
    sql = """
        UPDATE marks
        SET marks_obtained = %s,
            max_marks      = %s,
            exam_date      = %s
        WHERE mark_id = %s
    """
    db.execute_write(
        sql,
        (
            cleaned["marks_obtained"],
            cleaned["max_marks"],
            cleaned["exam_date"],
            mark_id,
        ),
    )
    return get_mark_by_id(mark_id)


def delete_mark(mark_id: int) -> None:
    """Delete a mark record by ID."""
    get_mark_by_id(mark_id)
    db.execute_write("DELETE FROM marks WHERE mark_id = %s", (mark_id,))
