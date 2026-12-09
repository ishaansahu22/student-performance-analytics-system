"""Flask blueprint registration helper."""

from __future__ import annotations

from flask import Flask

from routes.analytics_routes import analytics_bp
from routes.course_routes import course_bp
from routes.main_routes import main_bp
from routes.marks_routes import marks_bp
from routes.student_routes import student_bp


def register_blueprints(app: Flask) -> None:
    """Attach all application blueprints to the Flask instance."""
    app.register_blueprint(main_bp)
    app.register_blueprint(student_bp, url_prefix="/api/students")
    app.register_blueprint(course_bp, url_prefix="/api/courses")
    app.register_blueprint(marks_bp, url_prefix="/api/marks")
    app.register_blueprint(analytics_bp, url_prefix="/api")
