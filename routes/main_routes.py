"""Main UI entry point and system health endpoints."""

from __future__ import annotations

from flask import Blueprint, jsonify, render_template

import db
from services.grading_service import get_grading_policy

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    """Serve the single-page academic analytics dashboard."""
    return render_template("index.html")


@main_bp.get("/api/health")
def health():
    """Return database connectivity status and active grading policy."""
    status = db.check_health()
    return jsonify({"status": "ok", "database": status, "grading_policy": get_grading_policy()}), 200


@main_bp.get("/api/grading-policy")
def grading_policy():
    """Expose configurable grading thresholds to the frontend."""
    return jsonify(get_grading_policy()), 200
