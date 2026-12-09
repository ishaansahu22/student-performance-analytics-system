"""Integration tests for database connectivity, CRUD APIs, analytics, and edge cases."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

import db
from app import create_app


class DatabaseAndApiTests(unittest.TestCase):
    """Test Flask endpoints and SQL queries against an isolated seeded database."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_academic.db"
        db.initialize_sqlite_database(self.db_path, seed=True)

        self.app = create_app(
            {
                "TESTING": True,
                "DB_BACKEND": "sqlite",
                "SQLITE_DB_PATH": str(self.db_path),
            }
        )
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_health_and_frontend_entry(self) -> None:
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn(b"EduPulse", home.data)

        health = self.client.get("/api/health")
        self.assertEqual(health.status_code, 200)
        payload = health.get_json()
        self.assertTrue(payload["database"]["connected"])

    def test_student_crud_search_and_profile(self) -> None:
        # Create
        create_res = self.client.post(
            "/api/students",
            json={
                "roll_number": "CS2027099",
                "full_name": "Zoya Khan",
                "email": "zoya.khan@example.edu",
                "department": "CSE",
                "semester": 5,
            },
        )
        self.assertEqual(create_res.status_code, 201)
        student_id = create_res.get_json()["student"]["student_id"]

        # Search by name and roll number
        search_res = self.client.get("/api/students?q=Zoya")
        self.assertEqual(search_res.status_code, 200)
        self.assertEqual(search_res.get_json()["count"], 1)

        roll_res = self.client.get("/api/students?q=CS2027099")
        self.assertEqual(roll_res.get_json()["count"], 1)

        # Update
        update_res = self.client.put(
            f"/api/students/{student_id}",
            json={
                "roll_number": "CS2027099",
                "full_name": "Zoya A. Khan",
                "email": "zoya.khan@example.edu",
                "department": "IT",
                "semester": 6,
            },
        )
        self.assertEqual(update_res.status_code, 200)
        self.assertEqual(update_res.get_json()["student"]["department"], "IT")

        # Academic Profile (empty marks initially)
        profile_res = self.client.get(f"/api/students/{student_id}/profile")
        self.assertEqual(profile_res.status_code, 200)
        self.assertEqual(profile_res.get_json()["summary"]["academic_standing"], "No Records")

        # Delete
        del_res = self.client.delete(f"/api/students/{student_id}")
        self.assertEqual(del_res.status_code, 200)

        missing_res = self.client.get(f"/api/students/{student_id}")
        self.assertEqual(missing_res.status_code, 404)

    def test_course_crud_and_referential_integrity(self) -> None:
        # Course 1 has linked marks -> delete must fail with 409 Conflict
        blocked = self.client.delete("/api/courses/1")
        self.assertEqual(blocked.status_code, 409)

        # Create an unused course and delete it cleanly
        created = self.client.post(
            "/api/courses",
            json={"course_code": "CS499", "course_name": "Distributed Systems", "credits": 4},
        )
        self.assertEqual(created.status_code, 201)
        course_id = created.get_json()["course"]["course_id"]

        deleted = self.client.delete(f"/api/courses/{course_id}")
        self.assertEqual(deleted.status_code, 200)

    def test_marks_crud_and_duplicate_guard(self) -> None:
        # Student 1 already has course 1 in seed data
        dup_res = self.client.post(
            "/api/marks",
            json={
                "student_id": 1,
                "course_id": 1,
                "marks_obtained": 88,
                "max_marks": 100,
                "exam_date": "2026-12-01",
            },
        )
        self.assertEqual(dup_res.status_code, 409)

        # Student 1 does NOT have course 5 in seed data
        add_res = self.client.post(
            "/api/marks",
            json={
                "student_id": 1,
                "course_id": 5,
                "marks_obtained": 85,
                "max_marks": 100,
                "exam_date": "2026-12-01",
            },
        )
        self.assertEqual(add_res.status_code, 201)
        mark = add_res.get_json()["mark"]
        self.assertEqual(mark["percentage"], 85.0)
        self.assertEqual(mark["grade"], "A")
        self.assertEqual(mark["status"], "Pass")

        # Update mark to failing score
        upd_res = self.client.put(
            f"/api/marks/{mark['mark_id']}",
            json={"marks_obtained": 32, "max_marks": 100, "exam_date": "2026-12-02"},
        )
        self.assertEqual(upd_res.status_code, 200)
        self.assertEqual(upd_res.get_json()["mark"]["grade"], "F")
        self.assertEqual(upd_res.get_json()["mark"]["status"], "Fail")

    def test_analytics_match_underlying_database_data(self) -> None:
        dash = self.client.get("/api/dashboard").get_json()
        self.assertEqual(dash["kpis"]["total_students"], 24)
        self.assertEqual(dash["kpis"]["total_courses"], 6)
        self.assertEqual(dash["kpis"]["total_assessments"], 84)

        analytics = self.client.get("/api/analytics?threshold=50&top_n=5").get_json()
        self.assertEqual(len(analytics["top_students"]), 5)
        self.assertTrue(len(analytics["students_below_threshold"]) > 0)
        for student in analytics["students_below_threshold"]:
            self.assertLess(student["average_percentage"], 50.0)

        # Verify course analytics average matches direct SQL query inside app context
        with self.app.app_context():
            direct_row = db.fetch_one(
                """
                SELECT ROUND(AVG(marks_obtained * 100.0 / max_marks), 2) AS avg_pct
                FROM marks WHERE course_id = 1
                """
            )
        course_1 = next(c for c in analytics["course_analytics"] if c["course_id"] == 1)
        self.assertEqual(course_1["average_percentage"], direct_row["avg_pct"])

    def test_validation_invalid_ids_and_sql_injection_protection(self) -> None:
        # Invalid JSON / fields
        bad_student = self.client.post(
            "/api/students",
            json={
                "roll_number": "A",
                "full_name": "X",
                "email": "not-an-email",
                "department": "CSE",
                "semester": 12,
            },
        )
        self.assertEqual(bad_student.status_code, 400)

        bad_marks = self.client.post(
            "/api/marks",
            json={
                "student_id": 1,
                "course_id": 6,
                "marks_obtained": 150,
                "max_marks": 100,
            },
        )
        self.assertEqual(bad_marks.status_code, 400)

        # Non-numeric & missing IDs
        self.assertEqual(self.client.get("/api/students/abc").status_code, 404)
        self.assertEqual(self.client.get("/api/students/999999").status_code, 404)

        # SQL injection attempt in search parameter
        sqli = self.client.get("/api/students?q=' OR 1=1; DROP TABLE students; --")
        self.assertEqual(sqli.status_code, 200)
        self.assertEqual(sqli.get_json()["count"], 0)
        # Confirm students table is intact
        all_students = self.client.get("/api/students").get_json()
        self.assertEqual(all_students["count"], 24)

    def test_empty_database_does_not_crash(self) -> None:
        empty_db_path = Path(self.temp_dir.name) / "empty.db"
        db.initialize_sqlite_database(empty_db_path, seed=False)
        empty_app = create_app(
            {
                "TESTING": True,
                "DB_BACKEND": "sqlite",
                "SQLITE_DB_PATH": str(empty_db_path),
            }
        )
        empty_client = empty_app.test_client()

        dash_res = empty_client.get("/api/dashboard")
        self.assertEqual(dash_res.status_code, 200)
        self.assertEqual(dash_res.get_json()["kpis"]["total_students"], 0)
        self.assertEqual(dash_res.get_json()["kpis"]["average_marks"], 0)

        analytics_res = empty_client.get("/api/analytics")
        self.assertEqual(analytics_res.status_code, 200)
        reports_res = empty_client.get("/api/reports")
        self.assertEqual(reports_res.status_code, 200)
        self.assertEqual(reports_res.get_json()["count"], 0)


if __name__ == "__main__":
    unittest.main()
