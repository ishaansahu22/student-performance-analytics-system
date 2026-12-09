-- ============================================================================
-- Student Performance Analytics and Management System
-- Database Schema (MySQL 8.0)
-- Normalized 3NF Relational Design
-- ============================================================================

CREATE DATABASE IF NOT EXISTS student_analytics_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE student_analytics_db;

-- Drop tables in reverse dependency order for clean re-initialization
DROP TABLE IF EXISTS marks;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS students;

-- ----------------------------------------------------------------------------
-- 1. Students Table
-- Stores core academic profile information for each enrolled student.
-- ----------------------------------------------------------------------------
CREATE TABLE students (
    student_id   INT AUTO_INCREMENT PRIMARY KEY,
    roll_number  VARCHAR(20)  NOT NULL,
    full_name    VARCHAR(100) NOT NULL,
    email        VARCHAR(120) NOT NULL,
    department   VARCHAR(50)  NOT NULL,
    semester     TINYINT UNSIGNED NOT NULL,
    created_at   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_students_roll_number UNIQUE (roll_number),
    CONSTRAINT uq_students_email       UNIQUE (email),
    CONSTRAINT chk_students_semester   CHECK (semester BETWEEN 1 AND 8)
) ENGINE=InnoDB;

-- Indexes to speed up name search and department/semester filtering
CREATE INDEX idx_students_full_name ON students (full_name);
CREATE INDEX idx_students_dept_sem  ON students (department, semester);

-- ----------------------------------------------------------------------------
-- 2. Courses Table
-- Stores academic course catalog details and credit weights.
-- ----------------------------------------------------------------------------
CREATE TABLE courses (
    course_id    INT AUTO_INCREMENT PRIMARY KEY,
    course_code  VARCHAR(20)  NOT NULL,
    course_name  VARCHAR(120) NOT NULL,
    credits      TINYINT UNSIGNED NOT NULL,
    created_at   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_courses_code    UNIQUE (course_code),
    CONSTRAINT chk_courses_credits CHECK (credits BETWEEN 1 AND 10)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 3. Marks Table
-- Junction/fact table linking students and courses with assessment scores.
-- ON DELETE CASCADE on student_id removes marks when a student is deleted.
-- ON DELETE RESTRICT on course_id prevents deleting courses with existing marks.
-- ----------------------------------------------------------------------------
CREATE TABLE marks (
    mark_id        INT AUTO_INCREMENT PRIMARY KEY,
    student_id     INT           NOT NULL,
    course_id      INT           NOT NULL,
    marks_obtained DECIMAL(5, 2) NOT NULL,
    max_marks      DECIMAL(5, 2) NOT NULL DEFAULT 100.00,
    exam_date      DATE          NOT NULL,
    created_at     TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_marks_student
        FOREIGN KEY (student_id) REFERENCES students (student_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_marks_course
        FOREIGN KEY (course_id) REFERENCES courses (course_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT uq_marks_student_course UNIQUE (student_id, course_id),
    CONSTRAINT chk_marks_max           CHECK (max_marks > 0),
    CONSTRAINT chk_marks_range         CHECK (marks_obtained >= 0 AND marks_obtained <= max_marks)
) ENGINE=InnoDB;

-- Indexes for analytical joins and aggregations
CREATE INDEX idx_marks_student ON marks (student_id);
CREATE INDEX idx_marks_course  ON marks (course_id);
