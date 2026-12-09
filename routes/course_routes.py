"""REST API endpoints for course catalog CRUD operations."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from services import course_service

course_bp = Blueprint("courses", __name__)


@course_bp.get("")
def list_courses():
    search = request.args.get("q", "")
    courses = course_service.list_courses(search=search)
    return jsonify({"courses": courses, "count": len(courses)}), 200


@course_bp.post("")
def create_course():
    payload = request.get_json(silent=True)
    course = course_service.create_course(payload)
    return jsonify({"message": "Course created successfully.", "course": course}), 201


@course_bp.get("/<int:course_id>")
def get_course(course_id: int):
    course = course_service.get_course_by_id(course_id)
    return jsonify({"course": course}), 200


@course_bp.put("/<int:course_id>")
def update_course(course_id: int):
    payload = request.get_json(silent=True)
    course = course_service.update_course(course_id, payload)
    return jsonify({"message": "Course updated successfully.", "course": course}), 200


@course_bp.delete("/<int:course_id>")
def delete_course(course_id: int):
    course_service.delete_course(course_id)
    return jsonify({"message": "Course deleted successfully."}), 200
