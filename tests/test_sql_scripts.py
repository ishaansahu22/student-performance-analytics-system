"""Tests verifying SQL script completeness and execution of views and analytics queries."""

from __future__ import annotations

import re
import sqlite3
import tempfile
import unittest
from pathlib import Path

import db

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "database"


class SqlScriptsTests(unittest.TestCase):
    """Validate SQL artifact requirements and execute views/queries against test DB."""

    def test_sql_files_meet_requirements(self) -> None:
        schema_sql = (DATABASE_DIR / "schema.sql").read_text(encoding="utf-8")
        sample_sql = (DATABASE_DIR / "sample_data.sql").read_text(encoding="utf-8")
        views_sql = (DATABASE_DIR / "views.sql").read_text(encoding="utf-8")
        queries_sql = (DATABASE_DIR / "queries.sql").read_text(encoding="utf-8")

        for table in ("CREATE TABLE students", "CREATE TABLE courses", "CREATE TABLE marks"):
            self.assertIn(table, schema_sql)
        self.assertIn("PRIMARY KEY", schema_sql)
        self.assertIn("FOREIGN KEY", schema_sql)

        view_matches = re.findall(r"CREATE\s+OR\s+REPLACE\s+VIEW", views_sql, flags=re.IGNORECASE)
        self.assertGreaterEqual(len(view_matches), 2)

        query_headers = re.findall(r"--\s*Query\s+\d+:", queries_sql)
        self.assertGreaterEqual(len(query_headers), 15)

        for keyword in ("SELECT", "WHERE", "ORDER BY", "GROUP BY", "HAVING", "INNER JOIN", "LEFT JOIN", "CASE", "UPDATE", "DELETE", "INSERT"):
            self.assertIn(keyword, queries_sql.upper())

        self.assertGreaterEqual(sample_sql.count("@example.edu"), 20)

    def test_views_and_sample_counts_execute_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "sql_check.db"
            db.initialize_sqlite_database(db_path, seed=True)

            conn = sqlite3.connect(str(db_path))
            try:
                students_count = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
                courses_count = conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
                marks_count = conn.execute("SELECT COUNT(*) FROM marks").fetchone()[0]

                self.assertGreaterEqual(students_count, 20)
                self.assertGreaterEqual(courses_count, 5)
                self.assertGreaterEqual(marks_count, 50)

                # Verify views return data cleanly
                summary_rows = conn.execute("SELECT * FROM vw_student_performance_summary").fetchall()
                course_rows = conn.execute("SELECT * FROM vw_course_analytics").fetchall()
                dept_rows = conn.execute("SELECT * FROM vw_department_semester_stats").fetchall()

                self.assertEqual(len(summary_rows), 24)
                self.assertEqual(len(course_rows), 6)
                self.assertGreater(len(dept_rows), 0)
            finally:
                conn.close()


if __name__ == "__main__":
    unittest.main()
