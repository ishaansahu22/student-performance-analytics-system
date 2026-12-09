"""Flask application factory and centralized error handling."""

from __future__ import annotations

from pathlib import Path

from flask import Flask, jsonify, request

import db
from config import Config
from routes import register_blueprints
from services.exceptions import AppError


def create_app(config_overrides: dict | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__)
    app.config.from_object(Config)

    if config_overrides:
        app.config.update(config_overrides)

    # Auto-initialize SQLite database only when explicitly running in sqlite mode
    if app.config.get("DB_BACKEND") == "sqlite":
        sqlite_path = Path(app.config["SQLITE_DB_PATH"])
        if not sqlite_path.exists():
            db.initialize_sqlite_database(sqlite_path, seed=True)

    register_blueprints(app)
    _register_error_handlers(app)
    return app


def _register_error_handlers(app: Flask) -> None:
    """Return consistent JSON error payloads for API routes."""

    @app.errorhandler(AppError)
    def handle_app_error(exc: AppError):
        return jsonify({"error": exc.message}), exc.status_code

    @app.errorhandler(db.DatabaseError)
    def handle_db_error(exc: db.DatabaseError):
        status_map = {
            "duplicate": 409,
            "fk_constraint": 409,
            "check_constraint": 400,
            "connection_error": 503,
        }
        status_code = status_map.get(exc.code, 500)
        return jsonify({"error": exc.message}), status_code

    @app.errorhandler(404)
    def handle_not_found(exc):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Requested API resource was not found."}), 404
        return exc

    @app.errorhandler(405)
    def handle_method_not_allowed(exc):
        if request.path.startswith("/api/"):
            return jsonify({"error": "HTTP method not allowed for this endpoint."}), 405
        return exc


app = create_app()

if __name__ == "__main__":
    app.run(
        host=app.config["APP_HOST"],
        port=app.config["APP_PORT"],
        debug=app.config["FLASK_DEBUG"],
    )
