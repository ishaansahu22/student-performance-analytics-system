"""Database connection management and parameterized query helpers."""

from __future__ import annotations

import datetime
import decimal
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from flask import current_app

try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
except ImportError:  # pragma: no cover - handled cleanly when driver is absent
    mysql = None  # type: ignore[assignment]

    class MySQLError(Exception):
        """Fallback exception type when mysql-connector-python is not installed."""
        errno = None


class DatabaseError(Exception):
    """Base database error with optional semantic classification."""

    def __init__(self, message: str, code: str = "db_error") -> None:
        super().__init__(message)
        self.message = message
        self.code = code


def _normalize_value(value: Any) -> Any:
    """Convert database-specific types (Decimal, date) into JSON-safe Python primitives."""
    if isinstance(value, decimal.Decimal):
        return float(value)
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()
    return value


def _normalize_row(row: dict[str, Any] | sqlite3.Row | None) -> dict[str, Any] | None:
    """Normalize a single result row into a plain dictionary."""
    if row is None:
        return None
    raw = dict(row)
    return {key: _normalize_value(val) for key, val in raw.items()}


def _adapt_sql_for_sqlite(sql: str) -> str:
    """Convert MySQL `%s` parameter placeholders into SQLite `?` placeholders."""
    return sql.replace("%s", "?")


def _translate_sqlite_integrity_error(exc: sqlite3.IntegrityError) -> DatabaseError:
    """Map SQLite integrity errors to clear semantic DatabaseError codes."""
    msg = str(exc).lower()
    if "unique" in msg:
        return DatabaseError("A record with this unique value already exists.", code="duplicate")
    if "foreign key" in msg:
        return DatabaseError(
            "Operation blocked by related academic records (foreign key constraint).",
            code="fk_constraint",
        )
    if "check" in msg:
        return DatabaseError("Provided value violates database range constraints.", code="check_constraint")
    return DatabaseError(f"Database integrity error: {exc}", code="integrity_error")


def _translate_mysql_error(exc: Any) -> DatabaseError:
    """Map MySQL error numbers to clear semantic DatabaseError codes."""
    errno = getattr(exc, "errno", None)
    if errno == 1062:
        return DatabaseError("A record with this unique value already exists.", code="duplicate")
    if errno in (1451, 1452):
        return DatabaseError(
            "Operation blocked by related academic records (foreign key constraint).",
            code="fk_constraint",
        )
    if errno in (3819, 4025):
        return DatabaseError("Provided value violates database range constraints.", code="check_constraint")
    if errno in (2003, 2005, 1045, 1049):
        return DatabaseError(f"Unable to connect to MySQL database: {exc}", code="connection_error")
    return DatabaseError(f"MySQL error: {exc}", code="db_error")


def initialize_sqlite_database(db_path: str | Path, seed: bool = True) -> None:
    """Create SQLite tables/views and optionally load realistic sample data."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    base_dir = Path(__file__).resolve().parent
    schema_file = base_dir / "database" / "sqlite_schema.sql"
    sample_file = base_dir / "database" / "sample_data.sql"

    conn = sqlite3.connect(str(path))
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(schema_file.read_text(encoding="utf-8"))
        if seed and sample_file.exists():
            # Reuse the single source of truth for sample data while skipping MySQL-only statements
            raw_sql = sample_file.read_text(encoding="utf-8")
            filtered_lines = [
                line
                for line in raw_sql.splitlines()
                if not line.strip().upper().startswith(("USE ", "ALTER TABLE "))
            ]
            conn.executescript("\n".join(filtered_lines))
        conn.commit()
    finally:
        conn.close()


def _get_backend() -> str:
    return current_app.config.get("DB_BACKEND", "mysql").lower()


@contextmanager
def get_connection() -> Iterator[tuple[str, Any]]:
    """Yield `(backend_name, connection)` and ensure clean commit/rollback/close."""
    backend = _get_backend()
    if backend == "sqlite":
        db_path = current_app.config["SQLITE_DB_PATH"]
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield "sqlite", conn
            conn.commit()
        except sqlite3.IntegrityError as exc:
            conn.rollback()
            raise _translate_sqlite_integrity_error(exc) from exc
        except sqlite3.Error as exc:
            conn.rollback()
            raise DatabaseError(f"SQLite error: {exc}", code="db_error") from exc
        finally:
            conn.close()
    elif backend == "mysql":
        if mysql is None:
            raise DatabaseError(
                "mysql-connector-python is not installed. Run: pip install -r requirements.txt",
                code="connection_error",
            )
        try:
            conn = mysql.connector.connect(
                host=current_app.config["DB_HOST"],
                port=current_app.config["DB_PORT"],
                user=current_app.config["DB_USER"],
                password=current_app.config["DB_PASSWORD"],
                database=current_app.config["DB_NAME"],
                autocommit=False,
            )
        except MySQLError as exc:
            raise _translate_mysql_error(exc) from exc

        try:
            yield "mysql", conn
            conn.commit()
        except MySQLError as exc:
            conn.rollback()
            raise _translate_mysql_error(exc) from exc
        finally:
            conn.close()
    else:
        raise DatabaseError(f"Unsupported DB_BACKEND '{backend}'. Use 'mysql' or 'sqlite'.", code="config_error")


def fetch_all(sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    """Execute a parameterized SELECT query and return all rows as dictionaries."""
    with get_connection() as (backend, conn):
        if backend == "sqlite":
            cursor = conn.execute(_adapt_sql_for_sqlite(sql), params)
            rows = cursor.fetchall()
            return [_normalize_row(row) for row in rows if row is not None]

        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            return [_normalize_row(row) for row in rows if row is not None]
        finally:
            cursor.close()


def fetch_one(sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
    """Execute a parameterized SELECT query and return a single row dictionary or None."""
    with get_connection() as (backend, conn):
        if backend == "sqlite":
            cursor = conn.execute(_adapt_sql_for_sqlite(sql), params)
            row = cursor.fetchone()
            return _normalize_row(row)

        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, params)
            row = cursor.fetchone()
            return _normalize_row(row)
        finally:
            cursor.close()


def execute_write(sql: str, params: tuple[Any, ...] = ()) -> tuple[int | None, int]:
    """Execute a parameterized INSERT/UPDATE/DELETE and return `(lastrowid, rowcount)`."""
    with get_connection() as (backend, conn):
        if backend == "sqlite":
            cursor = conn.execute(_adapt_sql_for_sqlite(sql), params)
            return cursor.lastrowid, cursor.rowcount

        cursor = conn.cursor()
        try:
            cursor.execute(sql, params)
            return cursor.lastrowid, cursor.rowcount
        finally:
            cursor.close()


def check_health() -> dict[str, Any]:
    """Verify live database connectivity and return backend metadata."""
    backend = _get_backend()
    row = fetch_one("SELECT 1 AS ok")
    return {
        "backend": backend,
        "connected": bool(row and row.get("ok") == 1),
    }
