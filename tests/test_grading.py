"""Unit tests for grading calculations, validation, and data-structure utilities."""

from __future__ import annotations

import unittest

from services.exceptions import ValidationError
from services.grading_service import (
    assign_grade,
    calculate_percentage,
    determine_pass_status,
    enrich_mark_record,
    group_marks_by_student,
    rank_top_k_students,
)


class GradingServiceTests(unittest.TestCase):
    """Verify percentage calculation, grade scale mapping, and pass/fail logic."""

    def test_calculate_percentage_standard_and_scaled(self) -> None:
        self.assertEqual(calculate_percentage(85, 100), 85.0)
        self.assertEqual(calculate_percentage(45, 50), 90.0)
        self.assertEqual(calculate_percentage(0, 100), 0.0)

    def test_calculate_percentage_rejects_invalid_ranges(self) -> None:
        with self.assertRaises(ValidationError):
            calculate_percentage(105, 100)
        with self.assertRaises(ValidationError):
            calculate_percentage(-1, 100)
        with self.assertRaises(ValidationError):
            calculate_percentage(10, 0)

    def test_assign_grade_boundaries(self) -> None:
        self.assertEqual(assign_grade(95.0), "A+")
        self.assertEqual(assign_grade(90.0), "A+")
        self.assertEqual(assign_grade(80.0), "A")
        self.assertEqual(assign_grade(70.0), "B+")
        self.assertEqual(assign_grade(60.0), "B")
        self.assertEqual(assign_grade(50.0), "C")
        self.assertEqual(assign_grade(40.0), "D")
        self.assertEqual(assign_grade(39.99), "F")

    def test_determine_pass_status(self) -> None:
        self.assertEqual(determine_pass_status(40.0, pass_threshold=40.0), "Pass")
        self.assertEqual(determine_pass_status(39.5, pass_threshold=40.0), "Fail")

    def test_enrich_mark_record(self) -> None:
        enriched = enrich_mark_record({"marks_obtained": 36, "max_marks": 40}, pass_threshold=40.0)
        self.assertEqual(enriched["percentage"], 90.0)
        self.assertEqual(enriched["grade"], "A+")
        self.assertEqual(enriched["status"], "Pass")

    def test_group_marks_and_rank_top_k(self) -> None:
        rows = [
            {"student_id": 1, "marks_obtained": 80, "max_marks": 100},
            {"student_id": 1, "marks_obtained": 90, "max_marks": 100},
            {"student_id": 2, "marks_obtained": 70, "max_marks": 100},
        ]
        grouped = group_marks_by_student(rows)
        self.assertEqual(len(grouped[1]), 2)
        self.assertEqual(len(grouped[2]), 1)

        summaries = [
            {"student_id": 1, "courses_taken": 2, "average_percentage": 85.0},
            {"student_id": 2, "courses_taken": 1, "average_percentage": 70.0},
            {"student_id": 3, "courses_taken": 3, "average_percentage": 92.0},
            {"student_id": 4, "courses_taken": 0, "average_percentage": 0.0},
        ]
        top_2 = rank_top_k_students(summaries, k=2)
        self.assertEqual([s["student_id"] for s in top_2], [3, 1])


if __name__ == "__main__":
    unittest.main()
