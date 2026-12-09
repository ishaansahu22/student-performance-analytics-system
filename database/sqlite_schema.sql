-- ============================================================================
-- Student Performance Analytics and Management System
-- SQLite 3 Equivalent Schema and Views (Used for local zero-config tests/demo)
-- Primary production schema is MySQL 8.0 in database/schema.sql & views.sql
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP VIEW IF EXISTS vw_department_semester_stats;
DROP VIEW IF EXISTS vw_course_analytics;
DROP VIEW IF EXISTS vw_student_performance_summary;

DROP TABLE IF EXISTS marks;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS students;

CREATE TABLE students (
    student_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_number  TEXT    NOT NULL UNIQUE,
    full_name    TEXT    NOT NULL,
    email        TEXT    NOT NULL UNIQUE,
    department   TEXT    NOT NULL,
    semester     INTEGER NOT NULL CHECK (semester BETWEEN 1 AND 8),
    created_at   TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_students_full_name ON students (full_name);
CREATE INDEX idx_students_dept_sem  ON students (department, semester);

CREATE TABLE courses (
    course_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    course_code  TEXT    NOT NULL UNIQUE,
    course_name  TEXT    NOT NULL,
    credits      INTEGER NOT NULL CHECK (credits BETWEEN 1 AND 10),
    created_at   TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE marks (
    mark_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id     INTEGER NOT NULL,
    course_id      INTEGER NOT NULL,
    marks_obtained REAL    NOT NULL,
    max_marks      REAL    NOT NULL DEFAULT 100.00 CHECK (max_marks > 0),
    exam_date      TEXT    NOT NULL,
    created_at     TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (student_id) REFERENCES students (student_id) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (course_id)  REFERENCES courses  (course_id)  ON DELETE RESTRICT ON UPDATE CASCADE,
    UNIQUE (student_id, course_id),
    CHECK (marks_obtained >= 0 AND marks_obtained <= max_marks)
);

CREATE INDEX idx_marks_student ON marks (student_id);
CREATE INDEX idx_marks_course  ON marks (course_id);

CREATE VIEW vw_student_performance_summary AS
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

CREATE VIEW vw_course_analytics AS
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

CREATE VIEW vw_department_semester_stats AS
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
