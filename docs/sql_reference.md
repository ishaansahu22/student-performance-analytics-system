# SQL Query Reference

All 18 reference queries are located in [`database/queries.sql`](../database/queries.sql) and the 3 analytical views are defined in [`database/views.sql`](../database/views.sql).

## Summary of Demonstrated SQL Concepts

| Concept | Where Used | Purpose |
| :--- | :--- | :--- |
| `SELECT`, `WHERE`, `ORDER BY` | Queries 1, 2 | Filter CSE 5th-semester students and multi-condition search (`AND`, `OR`, `BETWEEN`, `LIKE`) |
| `INNER JOIN` | Queries 3, 6, 7, 8, 9, 11, 12 | Combine `students`, `courses`, and `marks` for complete scorecards |
| `LEFT JOIN` | Queries 4, 5, 13, 14 | Preserve students or courses with zero assessments |
| `COUNT`, `AVG`, `MAX`, `MIN` | Queries 5, 13, 14 | Compute course, department, and semester statistics |
| `GROUP BY` + `HAVING` | Queries 6, 8, 11 | Filter aggregated student/course groups below target thresholds |
| `CASE` Statements | Queries 9, 10 & Views | Compute pass/fail counts and letter grades (`A+` to `F`) inside SQL |
| Subqueries (Scalar & Correlated) | Queries 11, 12 | Compare students against institution average and find per-course toppers |
| SQL Views | `views.sql` & Query 15 | Reusable `vw_student_performance_summary`, `vw_course_analytics`, `vw_department_semester_stats` |
| `INSERT`, `UPDATE`, `DELETE` | Queries 16, 17, 18 | Safe CRUD manipulation examples |
