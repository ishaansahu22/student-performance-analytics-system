"""Course catalog CRUD and referential integrity checks."""

from __future__ import annotations

import re
from typing import Any

import db
from services.exceptions import ConflictError, NotFoundError, ValidationError

COURSE_CODE_REGEX = re.compile(r"^[A-Za-z0-9_-]{2,20}$")


def validate_course_payload(data: dict[str, Any] | None) -> dict[str, Any]:
    """Validate and normalize incoming course payload."""
    if not isinstance(data, dict):
        raise ValidationError("Request body must be a JSON object.")

    course_code = str(data.get("course_code", "")).strip().upper()
    course_name = str(data.get("course_name", "")).strip()
    raw_credits = data.get("credits")

    if not COURSE_CODE_REGEX.match(course_code):
        raise ValidationError("Course code must be 2-20 alphanumeric characters (e.g., CS301).")
    if len(course_name) < 2 or len(course_name) > 120:
        raise ValidationError("Course name must be between 2 and 120 characters.")

    try:
        credits = int(raw_credits)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Credits must be an integer between 1 and 10.") from exc

    if credits < 1 or credits > 10:
        raise ValidationError("Credits must be between 1 and 10.")

    return {
        "course_code": course_code,
        "course_name": course_name,
        "credits": credits,
    }


def list_courses(search: str = "") -> list[dict[str, Any]]:
    """Return all courses with enrollment counts and average percentages."""
    params: list[Any] = []
    where_clause = ""
    cleaned_search = search.strip()
    if cleaned_search:
        like_term = f"%{cleaned_search}%"
        where_clause = "WHERE c.course_code LIKE %s OR c.course_name LIKE %s"
        params.extend([like_term, like_term])

    sql = f"""
        SELECT
            c.course_id,
            c.course_code,
            c.course_name,
            c.credits,
            c.created_at,
            COUNT(m.mark_id) AS enrolled_students,
            COALESCE(ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS average_percentage
        FROM courses c
        LEFT JOIN marks m ON c.course_id = m.course_id
        {where_clause}
        GROUP BY c.course_id, c.course_code, c.course_name, c.credits, c.created_at
        ORDER BY c.course_code ASC
    """
    return db.fetch_all(sql, tuple(params))


def get_course_by_id(course_id: int) -> dict[str, Any]:
    """Fetch a single course by ID or raise NotFoundError."""
    sql = """
        SELECT course_id, course_code, course_name, credits, created_at
        FROM courses
        WHERE course_id = %s
    """
    course = db.fetch_one(sql, (course_id,))
    if course is None:
        raise NotFoundError(f"Course with ID {course_id} was not found.")
    return course


def create_course(data: dict[str, Any] | None) -> dict[str, Any]:
    """Insert a new course record."""
    cleaned = validate_course_payload(data)
    sql = """
        INSERT INTO courses (course_code, course_name, credits)
        VALUES (%s, %s, %s)
    """
    try:
        new_id, _ = db.execute_write(
            sql,
            (cleaned["course_code"], cleaned["course_name"], cleaned["credits"]),
        )
    except db.DatabaseError as exc:
        if exc.code == "duplicate":
            raise ConflictError(f"Course code '{cleaned['course_code']}' already exists.") from exc
        raise

    return get_course_by_id(int(new_id))


def update_course(course_id: int, data: dict[str, Any] | None) -> dict[str, Any]:
    """Update an existing course record."""
    get_course_by_id(course_id)
    cleaned = validate_course_payload(data)
    sql = """
        UPDATE courses
        SET course_code = %s,
            course_name = %s,
            credits     = %s
        WHERE course_id = %s
    """
    try:
        db.execute_write(
            sql,
            (cleaned["course_code"], cleaned["course_name"], cleaned["credits"], course_id),
        )
    except db.DatabaseError as exc:
        if exc.code == "duplicate":
            raise ConflictError(f"Course code '{cleaned['course_code']}' is already in use.") from exc
        raise

    return get_course_by_id(course_id)


def delete_course(course_id: int) -> None:
    """Delete a course only if no student marks reference it."""
    get_course_by_id(course_id)
    usage = db.fetch_one(
        "SELECT COUNT(*) AS mark_count FROM marks WHERE course_id = %s",
        (course_id,),
    )
    linked_count = int(usage["mark_count"]) if usage else 0
    if linked_count > 0:
        raise ConflictError(
            f"Cannot delete course because {linked_count} student mark record(s) depend on it."
        )

    try:
        db.execute_write("DELETE FROM courses WHERE course_id = %s", (course_id,))
    except db.DatabaseError as exc:
        if exc.code == "fk_constraint":
            raise ConflictError(
                "Cannot delete course because linked student marks records exist."
            ) from exc
        raise
