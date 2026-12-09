"""REST API endpoints for dashboard, SQL analytics, and student reports."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from services import analytics_service
from services.exceptions import ValidationError

analytics_bp = Blueprint("analytics", __name__)


def _parse_float(raw_value: str | None, field_name: str) -> float | None:
    if raw_value is None or raw_value.strip() == "":
        return None
    try:
        return float(raw_value)
    except ValueError as exc:
        raise ValidationError(f"Query parameter '{field_name}' must be numeric.") from exc


def _parse_int(raw_value: str | None, field_name: str, default: int) -> int:
    if raw_value is None or raw_value.strip() == "":
        return default
    try:
        return int(raw_value)
    except ValueError as exc:
        raise ValidationError(f"Query parameter '{field_name}' must be an integer.") from exc


@analytics_bp.get("/dashboard")
def dashboard():
    return jsonify(analytics_service.get_dashboard_summary()), 200


@analytics_bp.get("/analytics")
def full_analytics():
    threshold = _parse_float(request.args.get("threshold"), "threshold")
    top_n = _parse_int(request.args.get("top_n"), "top_n", 5)
    return jsonify(analytics_service.get_full_analytics(threshold=threshold, top_n=top_n)), 200


@analytics_bp.get("/analytics/courses")
def course_analytics():
    return jsonify({"courses": analytics_service.get_course_analytics()}), 200


@analytics_bp.get("/analytics/top-students")
def top_students():
    limit = _parse_int(request.args.get("limit"), "limit", 5)
    return jsonify({"top_students": analytics_service.get_top_students(limit=limit)}), 200


@analytics_bp.get("/analytics/below-threshold")
def below_threshold():
    threshold = _parse_float(request.args.get("threshold"), "threshold")
    students = analytics_service.get_students_below_threshold(threshold=threshold)
    return jsonify({"students": students, "count": len(students)}), 200


@analytics_bp.get("/analytics/departments")
def department_stats():
    return jsonify({"departments": analytics_service.get_department_statistics()}), 200


@analytics_bp.get("/analytics/semesters")
def semester_stats():
    return jsonify({"semesters": analytics_service.get_semester_statistics()}), 200


@analytics_bp.get("/analytics/grades")
def grade_distribution():
    return jsonify({"grades": analytics_service.get_grade_distribution()}), 200


@analytics_bp.get("/reports")
def student_reports():
    search = request.args.get("q", "")
    department = request.args.get("department", "")
    raw_sem = request.args.get("semester")
    semester = None
    if raw_sem is not None and raw_sem.strip() != "":
        semester = _parse_int(raw_sem, "semester", 1)
    reports = analytics_service.get_student_reports(
        search=search,
        department=department,
        semester=semester,
    )
    return jsonify({"reports": reports, "count": len(reports)}), 200
