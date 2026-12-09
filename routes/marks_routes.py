"""REST API endpoints for student marks management."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from services import marks_service
from services.exceptions import ValidationError

marks_bp = Blueprint("marks", __name__)


def _parse_optional_int(raw_value: str | None, field_name: str) -> int | None:
    if raw_value is None or raw_value.strip() == "":
        return None
    try:
        return int(raw_value)
    except ValueError as exc:
        raise ValidationError(f"Query parameter '{field_name}' must be an integer.") from exc


@marks_bp.get("")
def list_marks():
    student_id = _parse_optional_int(request.args.get("student_id"), "student_id")
    course_id = _parse_optional_int(request.args.get("course_id"), "course_id")
    search = request.args.get("q", "")
    records = marks_service.list_marks(student_id=student_id, course_id=course_id, search=search)
    return jsonify({"marks": records, "count": len(records)}), 200


@marks_bp.post("")
def create_mark():
    payload = request.get_json(silent=True)
    record = marks_service.create_mark(payload)
    return jsonify({"message": "Marks recorded successfully.", "mark": record}), 201


@marks_bp.get("/<int:mark_id>")
def get_mark(mark_id: int):
    record = marks_service.get_mark_by_id(mark_id)
    return jsonify({"mark": record}), 200


@marks_bp.put("/<int:mark_id>")
def update_mark(mark_id: int):
    payload = request.get_json(silent=True)
    record = marks_service.update_mark(mark_id, payload)
    return jsonify({"message": "Marks updated successfully.", "mark": record}), 200


@marks_bp.delete("/<int:mark_id>")
def delete_mark(mark_id: int):
    marks_service.delete_mark(mark_id)
    return jsonify({"message": "Mark record deleted successfully."}), 200
