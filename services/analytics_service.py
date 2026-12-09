"""SQL-driven analytics and student performance reporting queries."""

from __future__ import annotations

from typing import Any

import db
from services.exceptions import ValidationError
from services.grading_service import (
    assign_grade,
    get_improvement_threshold,
    get_pass_threshold,
    group_marks_by_student,
)


def get_course_analytics() -> list[dict[str, Any]]:
    """Return average, highest, lowest, and pass percentage for every course via SQL."""
    pass_threshold = get_pass_threshold()
    sql = """
        SELECT
            c.course_id,
            c.course_code,
            c.course_name,
            c.credits,
            COUNT(m.mark_id) AS enrolled_students,
            COALESCE(ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS average_percentage,
            COALESCE(ROUND(MAX(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS highest_percentage,
            COALESCE(ROUND(MIN(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS lowest_percentage,
            SUM(CASE WHEN m.mark_id IS NOT NULL AND (m.marks_obtained * 100.0 / m.max_marks) >= %s THEN 1 ELSE 0 END) AS pass_count,
            SUM(CASE WHEN m.mark_id IS NOT NULL AND (m.marks_obtained * 100.0 / m.max_marks) < %s THEN 1 ELSE 0 END) AS fail_count,
            CASE
                WHEN COUNT(m.mark_id) = 0 THEN 0
                ELSE ROUND(
                    SUM(CASE WHEN (m.marks_obtained * 100.0 / m.max_marks) >= %s THEN 1 ELSE 0 END) * 100.0 / COUNT(m.mark_id),
                    2
                )
            END AS pass_percentage
        FROM courses c
        LEFT JOIN marks m ON c.course_id = m.course_id
        GROUP BY c.course_id, c.course_code, c.course_name, c.credits
        ORDER BY average_percentage DESC, c.course_code ASC
    """
    return db.fetch_all(sql, (pass_threshold, pass_threshold, pass_threshold))


def get_top_students(limit: int = 5) -> list[dict[str, Any]]:
    """Return top N students ranked by average percentage using SQL aggregation."""
    if limit < 1 or limit > 50:
        raise ValidationError("Limit must be between 1 and 50.")

    sql = """
        SELECT
            s.student_id,
            s.roll_number,
            s.full_name,
            s.department,
            s.semester,
            COUNT(m.mark_id) AS courses_taken,
            ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2) AS average_percentage
        FROM students s
        INNER JOIN marks m ON s.student_id = m.student_id
        GROUP BY s.student_id, s.roll_number, s.full_name, s.department, s.semester
        ORDER BY average_percentage DESC, courses_taken DESC, s.full_name ASC
        LIMIT %s
    """
    rows = db.fetch_all(sql, (limit,))
    for row in rows:
        row["overall_grade"] = assign_grade(float(row["average_percentage"]))
    return rows


def get_students_below_threshold(threshold: float | None = None) -> list[dict[str, Any]]:
    """Return students whose average percentage is strictly below the threshold."""
    effective_threshold = get_improvement_threshold() if threshold is None else threshold
    if effective_threshold < 0 or effective_threshold > 100:
        raise ValidationError("Threshold must be between 0 and 100.")

    sql = """
        SELECT
            s.student_id,
            s.roll_number,
            s.full_name,
            s.department,
            s.semester,
            COUNT(m.mark_id) AS courses_taken,
            ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2) AS average_percentage
        FROM students s
        INNER JOIN marks m ON s.student_id = m.student_id
        GROUP BY s.student_id, s.roll_number, s.full_name, s.department, s.semester
        HAVING AVG(m.marks_obtained * 100.0 / m.max_marks) < %s
        ORDER BY average_percentage ASC, s.full_name ASC
    """
    rows = db.fetch_all(sql, (effective_threshold,))
    for row in rows:
        row["overall_grade"] = assign_grade(float(row["average_percentage"]))
    return rows


def get_department_statistics() -> list[dict[str, Any]]:
    """Return student count, assessments, average marks, and pass rate per department."""
    pass_threshold = get_pass_threshold()
    sql = """
        SELECT
            s.department,
            COUNT(DISTINCT s.student_id) AS total_students,
            COUNT(m.mark_id) AS total_assessments,
            COALESCE(ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS average_percentage,
            CASE
                WHEN COUNT(m.mark_id) = 0 THEN 0
                ELSE ROUND(
                    SUM(CASE WHEN (m.marks_obtained * 100.0 / m.max_marks) >= %s THEN 1 ELSE 0 END) * 100.0 / COUNT(m.mark_id),
                    2
                )
            END AS pass_percentage
        FROM students s
        LEFT JOIN marks m ON s.student_id = m.student_id
        GROUP BY s.department
        ORDER BY average_percentage DESC, s.department ASC
    """
    return db.fetch_all(sql, (pass_threshold,))


def get_semester_statistics() -> list[dict[str, Any]]:
    """Return student count, average, highest, and lowest marks per semester."""
    pass_threshold = get_pass_threshold()
    sql = """
        SELECT
            s.semester,
            COUNT(DISTINCT s.student_id) AS total_students,
            COUNT(m.mark_id) AS total_assessments,
            COALESCE(ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS average_percentage,
            COALESCE(ROUND(MAX(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS highest_percentage,
            COALESCE(ROUND(MIN(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS lowest_percentage,
            CASE
                WHEN COUNT(m.mark_id) = 0 THEN 0
                ELSE ROUND(
                    SUM(CASE WHEN (m.marks_obtained * 100.0 / m.max_marks) >= %s THEN 1 ELSE 0 END) * 100.0 / COUNT(m.mark_id),
                    2
                )
            END AS pass_percentage
        FROM students s
        LEFT JOIN marks m ON s.student_id = m.student_id
        GROUP BY s.semester
        ORDER BY s.semester ASC
    """
    return db.fetch_all(sql, (pass_threshold,))


def get_grade_distribution() -> list[dict[str, Any]]:
    """Return assessment counts across all grades A+..F using a SQL CASE query."""
    sql = """
        SELECT
            CASE
                WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 90 THEN 'A+'
                WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 80 THEN 'A'
                WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 70 THEN 'B+'
                WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 60 THEN 'B'
                WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 50 THEN 'C'
                WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 40 THEN 'D'
                ELSE 'F'
            END AS grade,
            COUNT(*) AS count
        FROM marks m
        GROUP BY grade
    """
    rows = db.fetch_all(sql)
    counts_by_grade = {row["grade"]: int(row["count"]) for row in rows}
    ordered_grades = ["A+", "A", "B+", "B", "C", "D", "F"]
    return [{"grade": g, "count": counts_by_grade.get(g, 0)} for g in ordered_grades]


def get_dashboard_summary() -> dict[str, Any]:
    """Compute dashboard KPIs and chart datasets via SQL queries."""
    pass_threshold = get_pass_threshold()
    improvement_threshold = get_improvement_threshold()

    counts_row = db.fetch_one(
        """
        SELECT
            (SELECT COUNT(*) FROM students) AS total_students,
            (SELECT COUNT(*) FROM courses) AS total_courses,
            (SELECT COUNT(*) FROM marks) AS total_assessments,
            COALESCE((SELECT ROUND(AVG(marks_obtained * 100.0 / max_marks), 2) FROM marks), 0) AS average_marks
        """
    ) or {}

    standing_rows = db.fetch_all(
        """
        SELECT
            s.student_id,
            COUNT(m.mark_id) AS courses_taken,
            COALESCE(AVG(m.marks_obtained * 100.0 / m.max_marks), 0) AS avg_pct,
            SUM(CASE WHEN m.mark_id IS NOT NULL AND (m.marks_obtained * 100.0 / m.max_marks) < %s THEN 1 ELSE 0 END) AS fail_count
        FROM students s
        LEFT JOIN marks m ON s.student_id = m.student_id
        GROUP BY s.student_id
        """,
        (pass_threshold,),
    )

    students_passing = 0
    students_needing_improvement = 0
    for row in standing_rows:
        if int(row["courses_taken"]) == 0:
            continue
        if int(row["fail_count"]) > 0 or float(row["avg_pct"]) < improvement_threshold:
            students_needing_improvement += 1
        else:
            students_passing += 1

    return {
        "kpis": {
            "total_students": int(counts_row.get("total_students", 0)),
            "total_courses": int(counts_row.get("total_courses", 0)),
            "total_assessments": int(counts_row.get("total_assessments", 0)),
            "average_marks": float(counts_row.get("average_marks", 0.0)),
            "students_passing": students_passing,
            "students_needing_improvement": students_needing_improvement,
            "pass_threshold": pass_threshold,
            "improvement_threshold": improvement_threshold,
        },
        "top_students": get_top_students(limit=5),
        "course_performance": get_course_analytics(),
        "grade_distribution": get_grade_distribution(),
    }


def get_full_analytics(threshold: float | None = None, top_n: int = 5) -> dict[str, Any]:
    """Return the complete analytics suite for the Analytics page."""
    effective_threshold = get_improvement_threshold() if threshold is None else threshold
    return {
        "threshold": effective_threshold,
        "course_analytics": get_course_analytics(),
        "top_students": get_top_students(limit=top_n),
        "students_below_threshold": get_students_below_threshold(threshold=effective_threshold),
        "department_statistics": get_department_statistics(),
        "semester_statistics": get_semester_statistics(),
        "grade_distribution": get_grade_distribution(),
    }


def get_student_reports(
    search: str = "",
    department: str = "",
    semester: int | None = None,
) -> list[dict[str, Any]]:
    """Generate student-wise performance reports combining SQL summary and course marks."""
    pass_threshold = get_pass_threshold()
    improvement_threshold = get_improvement_threshold()

    conditions: list[str] = []
    params: list[Any] = []

    cleaned_search = search.strip()
    if cleaned_search:
        like_term = f"%{cleaned_search}%"
        conditions.append("(s.full_name LIKE %s OR s.roll_number LIKE %s)")
        params.extend([like_term, like_term])

    cleaned_dept = department.strip()
    if cleaned_dept:
        conditions.append("s.department = %s")
        params.append(cleaned_dept)

    if semester is not None:
        conditions.append("s.semester = %s")
        params.append(semester)

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    summary_sql = f"""
        SELECT
            s.student_id,
            s.roll_number,
            s.full_name,
            s.email,
            s.department,
            s.semester,
            COUNT(m.mark_id) AS courses_taken,
            COALESCE(ROUND(SUM(m.marks_obtained), 2), 0) AS total_marks_obtained,
            COALESCE(ROUND(SUM(m.max_marks), 2), 0) AS total_max_marks,
            COALESCE(ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS average_percentage,
            SUM(CASE WHEN m.mark_id IS NOT NULL AND (m.marks_obtained * 100.0 / m.max_marks) >= %s THEN 1 ELSE 0 END) AS courses_passed,
            SUM(CASE WHEN m.mark_id IS NOT NULL AND (m.marks_obtained * 100.0 / m.max_marks) < %s THEN 1 ELSE 0 END) AS courses_failed
        FROM students s
        LEFT JOIN marks m ON s.student_id = m.student_id
        {where_clause}
        GROUP BY s.student_id, s.roll_number, s.full_name, s.email, s.department, s.semester
        ORDER BY average_percentage DESC, s.roll_number ASC
    """
    summary_rows = db.fetch_all(summary_sql, (pass_threshold, pass_threshold, *params))

    all_marks = db.fetch_all(
        """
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
        ORDER BY c.course_code ASC
        """
    )
    marks_map = group_marks_by_student(all_marks)

    reports: list[dict[str, Any]] = []
    for row in summary_rows:
        sid = int(row["student_id"])
        courses_taken = int(row["courses_taken"])
        avg_pct = float(row["average_percentage"])
        failed = int(row["courses_failed"])
        if courses_taken == 0:
            standing = "No Records"
            overall_grade = "N/A"
        else:
            standing = (
                "Needs Improvement"
                if failed > 0 or avg_pct < improvement_threshold
                else "Passing"
            )
            overall_grade = assign_grade(avg_pct)

        reports.append(
            {
                **row,
                "overall_grade": overall_grade,
                "academic_standing": standing,
                "course_marks": marks_map.get(sid, []),
            }
        )

    return reports
