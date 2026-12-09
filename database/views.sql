-- ============================================================================
-- Student Performance Analytics and Management System
-- SQL Views for Reusable Analytics (MySQL 8.0)
-- ============================================================================

USE student_analytics_db;

-- ----------------------------------------------------------------------------
-- View 1: vw_student_performance_summary
-- Summarizes each student's overall marks, average percentage, grade, and
-- pass/fail counts across all enrolled courses.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_student_performance_summary AS
SELECT
    s.student_id,
    s.roll_number,
    s.full_name,
    s.email,
    s.department,
    s.semester,
    COUNT(m.mark_id) AS courses_taken,
    COALESCE(ROUND(SUM(m.marks_obtained), 2), 0) AS total_marks_obtained,
    COALESCE(ROUND(SUM(m.max_marks), 2), 0) AS total_max_marks,
    COALESCE(ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS average_percentage,
    SUM(CASE WHEN m.mark_id IS NOT NULL AND (m.marks_obtained * 100.0 / m.max_marks) >= 40.0 THEN 1 ELSE 0 END) AS courses_passed,
    SUM(CASE WHEN m.mark_id IS NOT NULL AND (m.marks_obtained * 100.0 / m.max_marks) < 40.0 THEN 1 ELSE 0 END) AS courses_failed,
    CASE
        WHEN COUNT(m.mark_id) = 0 THEN 'No Records'
        WHEN SUM(CASE WHEN (m.marks_obtained * 100.0 / m.max_marks) < 40.0 THEN 1 ELSE 0 END) > 0 THEN 'Needs Improvement'
        WHEN AVG(m.marks_obtained * 100.0 / m.max_marks) < 50.0 THEN 'Needs Improvement'
        ELSE 'Passing'
    END AS academic_standing,
    CASE
        WHEN COUNT(m.mark_id) = 0 THEN 'N/A'
        WHEN AVG(m.marks_obtained * 100.0 / m.max_marks) >= 90 THEN 'A+'
        WHEN AVG(m.marks_obtained * 100.0 / m.max_marks) >= 80 THEN 'A'
        WHEN AVG(m.marks_obtained * 100.0 / m.max_marks) >= 70 THEN 'B+'
        WHEN AVG(m.marks_obtained * 100.0 / m.max_marks) >= 60 THEN 'B'
        WHEN AVG(m.marks_obtained * 100.0 / m.max_marks) >= 50 THEN 'C'
        WHEN AVG(m.marks_obtained * 100.0 / m.max_marks) >= 40 THEN 'D'
        ELSE 'F'
    END AS overall_grade
FROM students s
LEFT JOIN marks m ON s.student_id = m.student_id
GROUP BY s.student_id, s.roll_number, s.full_name, s.email, s.department, s.semester;

-- ----------------------------------------------------------------------------
-- View 2: vw_course_analytics
-- Aggregates enrollment count, average percentage, highest/lowest scores,
-- and pass percentage for each course.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_course_analytics AS
SELECT
    c.course_id,
    c.course_code,
    c.course_name,
    c.credits,
    COUNT(m.mark_id) AS enrolled_students,
    COALESCE(ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS average_percentage,
    COALESCE(ROUND(MAX(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS highest_percentage,
    COALESCE(ROUND(MIN(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS lowest_percentage,
    SUM(CASE WHEN m.mark_id IS NOT NULL AND (m.marks_obtained * 100.0 / m.max_marks) >= 40.0 THEN 1 ELSE 0 END) AS pass_count,
    SUM(CASE WHEN m.mark_id IS NOT NULL AND (m.marks_obtained * 100.0 / m.max_marks) < 40.0 THEN 1 ELSE 0 END) AS fail_count,
    CASE
        WHEN COUNT(m.mark_id) = 0 THEN 0
        ELSE ROUND(
            SUM(CASE WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 40.0 THEN 1 ELSE 0 END) * 100.0 / COUNT(m.mark_id),
            2
        )
    END AS pass_percentage
FROM courses c
LEFT JOIN marks m ON c.course_id = m.course_id
GROUP BY c.course_id, c.course_code, c.course_name, c.credits;

-- ----------------------------------------------------------------------------
-- View 3: vw_department_semester_stats
-- Summarizes student counts and academic performance grouped by department
-- and semester.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_department_semester_stats AS
SELECT
    s.department,
    s.semester,
    COUNT(DISTINCT s.student_id) AS total_students,
    COUNT(m.mark_id) AS total_assessments,
    COALESCE(ROUND(AVG(m.marks_obtained * 100.0 / m.max_marks), 2), 0) AS average_percentage,
    CASE
        WHEN COUNT(m.mark_id) = 0 THEN 0
        ELSE ROUND(
            SUM(CASE WHEN (m.marks_obtained * 100.0 / m.max_marks) >= 40.0 THEN 1 ELSE 0 END) * 100.0 / COUNT(m.mark_id),
            2
        )
    END AS pass_percentage
FROM students s
LEFT JOIN marks m ON s.student_id = m.student_id
GROUP BY s.department, s.semester;
