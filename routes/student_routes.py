"""REST API endpoints for student CRUD and academic profiles."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from services import student_service
from services.exceptions import ValidationError

student_bp = Blueprint("students", __name__)


def _parse_optional_int(raw_value: str | None, field_name: str) -> int | None:
    if raw_value is None or raw_value.strip() == "":
        return None
    try:
        return int(raw_value)
    except ValueError as exc:
        raise ValidationError(f"Query parameter '{field_name}' must be an integer.") from exc


@student_bp.get("")
def list_students():
    search = request.args.get("q", "")
    department = request.args.get("department", "")
    semester = _parse_optional_int(request.args.get("semester"), "semester")
    students = student_service.list_students(search=search, department=department, semester=semester)
    return jsonify({"students": students, "count": len(students)}), 200


@student_bp.post("")
def create_student():
    payload = request.get_json(silent=True)
    student = student_service.create_student(payload)
    return jsonify({"message": "Student created successfully.", "student": student}), 201


@student_bp.get("/<int:student_id>")
def get_student(student_id: int):
    student = student_service.get_student_by_id(student_id)
    return jsonify({"student": student}), 200


@student_bp.put("/<int:student_id>")
def update_student(student_id: int):
    payload = request.get_json(silent=True)
    student = student_service.update_student(student_id, payload)
    return jsonify({"message": "Student updated successfully.", "student": student}), 200


@student_bp.delete("/<int:student_id>")
def delete_student(student_id: int):
    student_service.delete_student(student_id)
    return jsonify({"message": "Student deleted successfully."}), 200


@student_bp.get("/<int:student_id>/profile")
def get_student_profile(student_id: int):
    profile = student_service.get_student_profile(student_id)
    return jsonify(profile), 200
