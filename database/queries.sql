-- ============================================================================
-- Student Performance Analytics and Management System
-- Comprehensive SQL Query Reference (18 Queries)
-- Demonstrates: SELECT, WHERE, ORDER BY, GROUP BY, HAVING, INNER JOIN,
-- LEFT JOIN, COUNT, AVG, MAX, MIN, Subqueries, CASE, INSERT, UPDATE, DELETE,
-- and Multi-Condition Filtering.
-- ============================================================================

USE student_analytics_db;

-- ----------------------------------------------------------------------------
-- Query 1: Basic SELECT with WHERE and ORDER BY
-- Retrieve all 5th-semester Computer Science (CSE) students ordered by name.
-- ----------------------------------------------------------------------------
SELECT student_id, roll_number, full_name, email, department, semester
FROM students
WHERE department = 'CSE' AND semester = 5
ORDER BY full_name ASC;

-- ----------------------------------------------------------------------------
-- Query 2: Multi-condition filtering (AND, OR, LIKE, BETWEEN)
-- Find students in CSE or AI&DS between semesters 4 and 6 whose name contains 'a'.
-- ----------------------------------------------------------------------------
SELECT student_id, roll_number, full_name, department, semester
FROM students
WHERE (department = 'CSE' OR department = 'AI&DS')
  AND semester BETWEEN 4 AND 6
  AND full_name LIKE '%a%'
ORDER BY semester DESC, full_name ASC;

-- ----------------------------------------------------------------------------
-- Query 3: INNER JOIN across three tables
-- Display detailed student-course marks with calculated percentage.
-- ----------------------------------------------------------------------------
SELECT
    s.roll_number,
    s.full_name,
    c.course_code,
    c.course_name,
    m.marks_obtained,
    m.max_marks,
    ROUND((m.marks_obtained * 100.0 / m.max_marks), 2) AS percentage
FROM marks m
INNER JOIN students s ON m.student_id = s.student_id
INNER JOIN courses c  ON m.course_id = c.course_id
ORDER BY s.roll_number ASC, c.course_code ASC;

-- ----------------------------------------------------------------------------
-- Query 4: LEFT JOIN to detect students without any recorded marks
-- Useful for identifying unassessed or newly registered students.
-- ----------------------------------------------------------------------------
SELECT
    s.student_id,
    s.roll_number,
    s.full_name,
    s.department,
    COUNT(m.mark_id) AS assessment_count
FROM students s
LEFT JOIN marks m ON s.student_id = m.student_id
GROUP BY s.student_id, s.roll_number, s.full_name, s.department
ORDER BY assessment_count ASC, s.full_name ASC;

-- ----------------------------------------------------------------------------
-- Query 5: Aggregate functions (COUNT, AVG, MAX, MIN) + GROUP BY
-- Calculate average, highest, and lowest marks by course.
-- ----------------------------------------------------------------------------
SELECT
    c.course_code,
    c.course_name,
    COUNT(m.mark_id) AS total_students,
    ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2) AS avg_percentage,
    ROUND(MAX(m.marks_obtained * 100.0 / m.max_marks), 2) AS highest_percentage,
    ROUND(MIN(m.marks_obtained * 100.0 / m.max_marks), 2) AS lowest_percentage
FROM courses c
LEFT JOIN marks m ON c.course_id = m.course_id
GROUP BY c.course_id, c.course_code, c.course_name
ORDER BY avg_percentage DESC;

-- ----------------------------------------------------------------------------
-- Query 6: GROUP BY with HAVING clause
-- Find courses where the average percentage is below 70% and at least 5 students
-- were evaluated.
-- ----------------------------------------------------------------------------
SELECT
    c.course_code,
    c.course_name,
    COUNT(m.mark_id) AS evaluated_count,
    ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2) AS avg_percentage
FROM courses c
INNER JOIN marks m ON c.course_id = m.course_id
GROUP BY c.course_id, c.course_code, c.course_name
HAVING COUNT(m.mark_id) >= 5 AND AVG(m.marks_obtained * 100.0 / m.max_marks) < 70.0
ORDER BY avg_percentage ASC;

-- ----------------------------------------------------------------------------
-- Query 7: Top 5 Students by Average Score
-- Ranks students using aggregate AVG and LIMIT.
-- ----------------------------------------------------------------------------
SELECT
    s.student_id,
    s.roll_number,
    s.full_name,
    s.department,
    COUNT(m.mark_id) AS courses_completed,
    ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2) AS average_percentage
FROM students s
INNER JOIN marks m ON s.student_id = m.student_id
GROUP BY s.student_id, s.roll_number, s.full_name, s.department
ORDER BY average_percentage DESC
LIMIT 5;

-- ----------------------------------------------------------------------------
-- Query 8: Students Below a Performance Threshold (e.g., < 60%)
-- Uses GROUP BY + HAVING to identify students requiring academic mentoring.
-- ----------------------------------------------------------------------------
SELECT
    s.student_id,
    s.roll_number,
    s.full_name,
    s.department,
    s.semester,
    ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2) AS average_percentage
FROM students s
INNER JOIN marks m ON s.student_id = m.student_id
GROUP BY s.student_id, s.roll_number, s.full_name, s.department, s.semester
HAVING AVG(m.marks_obtained * 100.0 / m.max_marks) < 60.0
ORDER BY average_percentage ASC;

-- ----------------------------------------------------------------------------
-- Query 9: Course-wise Pass Percentage using CASE inside SUM
-- Pass threshold is 40.0%.
-- ----------------------------------------------------------------------------
SELECT
    c.course_code,
    c.course_name,
    COUNT(m.mark_id) AS total_appeared,
    SUM(CASE WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 40.0 THEN 1 ELSE 0 END) AS passed_count,
    SUM(CASE WHEN (m.marks_obtained * 100.0 / m.max_marks) < 40.0 THEN 1 ELSE 0 END) AS failed_count,
    ROUND(
        SUM(CASE WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 40.0 THEN 1 ELSE 0 END) * 100.0 / COUNT(m.mark_id),
        2
    ) AS pass_percentage
FROM courses c
INNER JOIN marks m ON c.course_id = m.course_id
GROUP BY c.course_id, c.course_code, c.course_name
ORDER BY pass_percentage DESC;

-- ----------------------------------------------------------------------------
-- Query 10: Grade Distribution using CASE Statement
-- Categorizes individual marks into letter grades A+ through F.
-- ----------------------------------------------------------------------------
SELECT
    CASE
        WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 90 THEN 'A+'
        WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 80 THEN 'A'
        WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 70 THEN 'B+'
        WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 60 THEN 'B'
        WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 50 THEN 'C'
        WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 40 THEN 'D'
        ELSE 'F'
    END AS grade,
    COUNT(*) AS record_count
FROM marks m
GROUP BY grade
ORDER BY MIN(m.marks_obtained * 100.0 / m.max_marks) DESC;

-- ----------------------------------------------------------------------------
-- Query 11: Scalar Subquery
-- Find students whose average percentage exceeds the overall institution average.
-- ----------------------------------------------------------------------------
SELECT
    s.roll_number,
    s.full_name,
    s.department,
    ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2) AS student_avg
FROM students s
INNER JOIN marks m ON s.student_id = m.student_id
GROUP BY s.student_id, s.roll_number, s.full_name, s.department
HAVING AVG(m.marks_obtained * 100.0 / m.max_marks) > (
    SELECT AVG(marks_obtained * 100.0 / max_marks) FROM marks
)
ORDER BY student_avg DESC;

-- ----------------------------------------------------------------------------
-- Query 12: Correlated Subquery
-- Find the top-scoring student in each course.
-- ----------------------------------------------------------------------------
SELECT
    c.course_code,
    c.course_name,
    s.roll_number,
    s.full_name,
    ROUND(m.marks_obtained * 100.0 / m.max_marks, 2) AS percentage
FROM marks m
INNER JOIN students s ON m.student_id = s.student_id
INNER JOIN courses c  ON m.course_id = c.course_id
WHERE (m.marks_obtained * 100.0 / m.max_marks) = (
    SELECT MAX(m2.marks_obtained * 100.0 / m2.max_marks)
    FROM marks m2
    WHERE m2.course_id = m.course_id
)
ORDER BY c.course_code ASC;

-- ----------------------------------------------------------------------------
-- Query 13: Department-wise Student Statistics
-- Aggregates total students, evaluations, average, and pass rate by department.
-- ----------------------------------------------------------------------------
SELECT
    s.department,
    COUNT(DISTINCT s.student_id) AS total_students,
    COUNT(m.mark_id) AS total_assessments,
    ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2) AS avg_percentage,
    ROUND(
        SUM(CASE WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 40.0 THEN 1 ELSE 0 END) * 100.0 / COUNT(m.mark_id),
        2
    ) AS pass_rate
FROM students s
LEFT JOIN marks m ON s.student_id = m.student_id
GROUP BY s.department
ORDER BY avg_percentage DESC;

-- ----------------------------------------------------------------------------
-- Query 14: Semester-wise Performance Summary
-- Compares academic performance across semesters.
-- ----------------------------------------------------------------------------
SELECT
    s.semester,
    COUNT(DISTINCT s.student_id) AS student_count,
    COUNT(m.mark_id) AS marks_entries,
    ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2) AS avg_percentage,
    ROUND(MAX(m.marks_obtained * 100.0 / m.max_marks), 2) AS max_percentage,
    ROUND(MIN(m.marks_obtained * 100.0 / m.max_marks), 2) AS min_percentage
FROM students s
LEFT JOIN marks m ON s.student_id = m.student_id
GROUP BY s.semester
ORDER BY s.semester ASC;

-- ----------------------------------------------------------------------------
-- Query 15: Querying a SQL View
-- Retrieve all students flagged as 'Needs Improvement' from the summary view.
-- ----------------------------------------------------------------------------
SELECT roll_number, full_name, department, semester, average_percentage, overall_grade, academic_standing
FROM vw_student_performance_summary
WHERE academic_standing = 'Needs Improvement'
ORDER BY average_percentage ASC;

-- ----------------------------------------------------------------------------
-- Query 16: INSERT Statement Example
-- Add a new elective course (safe to test; roll back or delete afterwards).
-- ----------------------------------------------------------------------------
INSERT INTO courses (course_code, course_name, credits)
VALUES ('CS399', 'Cloud Computing Fundamentals', 3);

-- ----------------------------------------------------------------------------
-- Query 17: UPDATE Statement Example
-- Update course credits for the newly inserted course.
-- ----------------------------------------------------------------------------
UPDATE courses
SET credits = 4
WHERE course_code = 'CS399';

-- ----------------------------------------------------------------------------
-- Query 18: DELETE Statement Example
-- Remove the test course when no marks records depend on it.
-- ----------------------------------------------------------------------------
DELETE FROM courses
WHERE course_code = 'CS399';
