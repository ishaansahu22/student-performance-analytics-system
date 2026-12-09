"""Student CRUD, search, validation, and academic profile logic."""

from __future__ import annotations

import re
from typing import Any

import db
from services.exceptions import ConflictError, NotFoundError, ValidationError
from services.grading_service import (
    assign_grade,
    enrich_mark_record,
    get_improvement_threshold,
    get_pass_threshold,
)

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
ROLL_REGEX = re.compile(r"^[A-Za-z0-9_-]{3,20}$")


def validate_student_payload(data: dict[str, Any] | None) -> dict[str, Any]:
    """Validate and normalize incoming student data."""
    if not isinstance(data, dict):
        raise ValidationError("Request body must be a JSON object.")

    roll_number = str(data.get("roll_number", "")).strip().upper()
    full_name = str(data.get("full_name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    department = str(data.get("department", "")).strip()
    raw_semester = data.get("semester")

    if not ROLL_REGEX.match(roll_number):
        raise ValidationError("Roll number must be 3-20 alphanumeric characters (letters, digits, '-' or '_').")
    if len(full_name) < 2 or len(full_name) > 100:
        raise ValidationError("Full name must be between 2 and 100 characters.")
    if not EMAIL_REGEX.match(email) or len(email) > 120:
        raise ValidationError("Please provide a valid email address.")
    if len(department) < 2 or len(department) > 50:
        raise ValidationError("Department must be between 2 and 50 characters.")

    try:
        semester = int(raw_semester)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Semester must be an integer between 1 and 8.") from exc

    if semester < 1 or semester > 8:
        raise ValidationError("Semester must be between 1 and 8.")

    return {
        "roll_number": roll_number,
        "full_name": full_name,
        "email": email,
        "department": department,
        "semester": semester,
    }


def list_students(
    search: str = "",
    department: str = "",
    semester: int | None = None,
) -> list[dict[str, Any]]:
    """Return students filtered optionally by name/roll search, department, and semester."""
    conditions: list[str] = []
    params: list[Any] = []

    cleaned_search = search.strip()
    if cleaned_search:
        like_term = f"%{cleaned_search}%"
        conditions.append("(s.full_name LIKE %s OR s.roll_number LIKE %s OR s.email LIKE %s)")
        params.extend([like_term, like_term, like_term])

    cleaned_dept = department.strip()
    if cleaned_dept:
        conditions.append("s.department = %s")
        params.append(cleaned_dept)

    if semester is not None:
        conditions.append("s.semester = %s")
        params.append(semester)

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    sql = f"""
        SELECT
            s.student_id,
            s.roll_number,
            s.full_name,
            s.email,
            s.department,
            s.semester,
            s.created_at,
            COUNT(m.mark_id) AS courses_taken,
            COALESCE(ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS average_percentage
        FROM students s
        LEFT JOIN marks m ON s.student_id = m.student_id
        {where_clause}
        GROUP BY s.student_id, s.roll_number, s.full_name, s.email, s.department, s.semester, s.created_at
        ORDER BY s.student_id DESC
    """
    return db.fetch_all(sql, tuple(params))


def get_student_by_id(student_id: int) -> dict[str, Any]:
    """Fetch a single student by ID or raise NotFoundError."""
    sql = """
        SELECT student_id, roll_number, full_name, email, department, semester, created_at
        FROM students
        WHERE student_id = %s
    """
    student = db.fetch_one(sql, (student_id,))
    if student is None:
        raise NotFoundError(f"Student with ID {student_id} was not found.")
    return student


def create_student(data: dict[str, Any] | None) -> dict[str, Any]:
    """Create a new student record after validating inputs."""
    cleaned = validate_student_payload(data)
    sql = """
        INSERT INTO students (roll_number, full_name, email, department, semester)
        VALUES (%s, %s, %s, %s, %s)
    """
    try:
        new_id, _ = db.execute_write(
            sql,
            (
                cleaned["roll_number"],
                cleaned["full_name"],
                cleaned["email"],
                cleaned["department"],
                cleaned["semester"],
            ),
        )
    except db.DatabaseError as exc:
        if exc.code == "duplicate":
            raise ConflictError("A student with this roll number or email already exists.") from exc
        raise

    return get_student_by_id(int(new_id))


def update_student(student_id: int, data: dict[str, Any] | None) -> dict[str, Any]:
    """Update an existing student record."""
    get_student_by_id(student_id)
    cleaned = validate_student_payload(data)
    sql = """
        UPDATE students
        SET roll_number = %s,
            full_name   = %s,
            email       = %s,
            department  = %s,
            semester    = %s
        WHERE student_id = %s
    """
    try:
        db.execute_write(
            sql,
            (
                cleaned["roll_number"],
                cleaned["full_name"],
                cleaned["email"],
                cleaned["department"],
                cleaned["semester"],
                student_id,
            ),
        )
    except db.DatabaseError as exc:
        if exc.code == "duplicate":
            raise ConflictError("Another student already uses this roll number or email.") from exc
        raise

    return get_student_by_id(student_id)


def delete_student(student_id: int) -> None:
    """Delete a student record (cascades to their marks)."""
    get_student_by_id(student_id)
    db.execute_write("DELETE FROM students WHERE student_id = %s", (student_id,))


def get_student_profile(student_id: int) -> dict[str, Any]:
    """Return a student's complete academic profile, course marks, and standing."""
    student = get_student_by_id(student_id)

    marks_sql = """
        SELECT
            m.mark_id,
            m.student_id,
            m.course_id,
            c.course_code,
            c.course_name,
            c.credits,
            m.marks_obtained,
            m.max_marks,
            m.exam_date
        FROM marks m
        INNER JOIN courses c ON m.course_id = c.course_id
        WHERE m.student_id = %s
        ORDER BY c.course_code ASC
    """
    raw_marks = db.fetch_all(marks_sql, (student_id,))
    enriched_marks = [enrich_mark_record(row) for row in raw_marks]

    pass_threshold = get_pass_threshold()
    improvement_threshold = get_improvement_threshold()

    courses_taken = len(enriched_marks)
    if courses_taken == 0:
        summary = {
            "courses_taken": 0,
            "total_marks_obtained": 0.0,
            "total_max_marks": 0.0,
            "average_percentage": 0.0,
            "overall_grade": "N/A",
            "courses_passed": 0,
            "courses_failed": 0,
            "academic_standing": "No Records",
        }
    else:
        total_obtained = round(sum(item["marks_obtained"] for item in enriched_marks), 2)
        total_max = round(sum(item["max_marks"] for item in enriched_marks), 2)
        avg_pct = round(sum(item["percentage"] for item in enriched_marks) / courses_taken, 2)
        passed = sum(1 for item in enriched_marks if item["percentage"] >= pass_threshold)
        failed = courses_taken - passed
        standing = (
            "Needs Improvement"
            if failed > 0 or avg_pct < improvement_threshold
            else "Passing"
        )
        summary = {
            "courses_taken": courses_taken,
            "total_marks_obtained": total_obtained,
            "total_max_marks": total_max,
            "average_percentage": avg_pct,
            "overall_grade": assign_grade(avg_pct),
            "courses_passed": passed,
            "courses_failed": failed,
            "academic_standing": standing,
        }

    return {
        "student": student,
        "summary": summary,
        "marks": enriched_marks,
    }
