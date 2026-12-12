# Student Performance Analytics and Management System

A full-stack academic analytics and student record management web application built with **MySQL 8.0**, **Python (Flask)**, **HTML5**, **CSS3**, and **Vanilla JavaScript**.

Designed as a clean, practical portfolio project demonstrating relational database design, SQL analytics, REST API engineering, basic data structures, and responsive frontend development.

---

## 1. Problem Statement

Educational departments often track student profiles, course catalogs, and exam scores across disconnected spreadsheets. This makes it difficult to:
- Enforce data integrity (such as preventing duplicate marks or deleting courses with active scores).
- Quickly identify students falling behind pass thresholds.
- Generate course-wise, department-wise, and semester-wise academic summaries without manual formulas.

## 2. Project Objectives

- Design a normalized **3NF MySQL 8.0 relational database** (`students`, `courses`, `marks`) with primary/foreign keys, constraints, indexes, and analytical SQL views.
- Build a modular **Python Flask REST API** using parameterized SQL queries (`mysql-connector-python`) to prevent SQL injection.
- Provide a **responsive Vanilla JS dashboard** supporting full CRUD workflows, SQL-backed analytics, configurable grading, and printable/CSV-exportable student performance reports.

## 3. Features

- **Dashboard**: KPI cards (total students, total courses, overall average marks, passing students, students requiring improvement), top 5 performing students, course-wise average bar chart, and grade distribution chart.
- **Student Management**: Add, search (by name, roll number, or email), filter (by department/semester), edit, delete (with confirmation), and inspect individual student academic profiles.
- **Course Management**: Add, search, edit, and delete courses while blocking deletion when linked marks exist (`ON DELETE RESTRICT`).
- **Marks Management**: Record and update student-course scores, automatically calculate percentage, letter grade, and pass/fail status using a configurable grading scale.
- **SQL Analytics**: Course-wise average/highest/lowest/pass percentage, top 5 students, dynamic threshold filtering (students below target %), department-wise statistics, semester-wise performance, and grade distribution.
- **Performance Reports**: Student-wise academic transcripts with filter, CSV export, and print support.

## 4. Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Database** | MySQL 8.0 (Primary), SQLite 3 (Optional zero-setup test/demo mode) |
| **DB Connectivity** | `mysql-connector-python` |
| **Backend** | Python 3.10+, Flask 3.1+, `python-dotenv` |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript (`fetch` API), Chart.js (with CSS fallback) |
| **Testing** | Python `unittest` |

## 5. Architecture Overview

```text
Browser (HTML5 / CSS3 / Vanilla JS)
        │  fetch() JSON over HTTP
        ▼
Flask Routes (routes/*.py)          ── Input parsing & HTTP status mapping
        │
        ▼
Service Layer (services/*.py)       ── Validation, grading policy, DSA helpers
        │
        ▼
Database Layer (db.py)              ── Parameterized SQL via mysql-connector-python
        │
        ▼
MySQL 8.0 (student_analytics_db)    ── Tables, Constraints, Indexes, SQL Views
```

## 6. Database Schema Explanation

- **`students`**: Stores `student_id` (PK), `roll_number` (UNIQUE), `full_name`, `email` (UNIQUE), `department`, `semester` (`CHECK 1..8`), and `created_at`.
- **`courses`**: Stores `course_id` (PK), `course_code` (UNIQUE), `course_name`, `credits` (`CHECK 1..10`), and `created_at`.
- **`marks`**: Resolves the many-to-many relationship between students and courses with `mark_id` (PK), `student_id` (FK -> `students` `ON DELETE CASCADE`), `course_id` (FK -> `courses` `ON DELETE RESTRICT`), `marks_obtained`, `max_marks`, `exam_date`, and `UNIQUE (student_id, course_id)`.

## 7. Entity Relationship Diagram

```mermaid
erDiagram
    STUDENTS ||--o{ MARKS : earns
    COURSES  ||--o{ MARKS : evaluated_in

    STUDENTS {
        int student_id PK
        varchar roll_number UK
        varchar full_name
        varchar email UK
        varchar department
        tinyint semester
        timestamp created_at
    }

    COURSES {
        int course_id PK
        varchar course_code UK
        varchar course_name
        tinyint credits
        timestamp created_at
    }

    MARKS {
        int mark_id PK
        int student_id FK
        int course_id FK
        decimal marks_obtained
        decimal max_marks
        date exam_date
        timestamp created_at
    }
```

## 8. Configurable Grading System

Configured via `config.py` and `.env`:

| Percentage Range | Grade | Status |
| :--- | :--- | :--- |
| 90.00% – 100.00% | `A+` | Pass |
| 80.00% – 89.99% | `A` | Pass |
| 70.00% – 79.99% | `B+` | Pass |
| 60.00% – 69.99% | `B` | Pass |
| 50.00% – 59.99% | `C` | Pass |
| 40.00% – 49.99% | `D` | Pass (Minimum Pass) |
| Below 40.00% | `F` | Fail |

- `PASS_PERCENTAGE=40.0` (minimum score to pass an individual course)
- `IMPROVEMENT_THRESHOLD=50.0` (students averaging below 50% or failing any course are flagged as *Needs Improvement*)

---

## 9. Windows Installation Instructions

### Prerequisites
- Python 3.10 or higher
- MySQL Server 8.0 and MySQL Command Line Client (or MySQL Workbench)
- Git

### 10. MySQL 8.0 Setup (Windows)
1. Open **MySQL 8.0 Command Line Client** (or PowerShell if `mysql` is on `PATH`).
2. Run the schema, views, and sample data scripts in order:
```sql
SOURCE C:/path/to/student-performance-analytics-system/database/schema.sql;
SOURCE C:/path/to/student-performance-analytics-system/database/views.sql;
SOURCE C:/path/to/student-performance-analytics-system/database/sample_data.sql;
```
Or from PowerShell:
```powershell
mysql -u root -p < database\schema.sql
mysql -u root -p < database\views.sql
mysql -u root -p < database\sample_data.sql
```

### 11. Python Virtual Environment Setup (Windows PowerShell)
```powershell
cd student-performance-analytics-system
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 12. Dependency Installation
```powershell
pip install -r requirements.txt
```

### 13. Environment Variable Setup
Copy `.env.example` to `.env` and fill in your local MySQL credentials (never commit `.env` to GitHub):
```powershell
Copy-Item .env.example .env
```
Example `.env` values:
```env
DB_BACKEND=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_local_mysql_password
DB_NAME=student_analytics_db
```
> **Zero-Setup SQLite Mode (Optional):** If you want to test the application locally before installing MySQL 8.0, set `DB_BACKEND=sqlite` in `.env` — Flask will automatically initialize a local SQLite database with the same schema, views, and sample data.

### 14. Running the Flask Application
```powershell
python app.py
```

### 15. Accessing the Frontend
Open your browser and navigate to:
```text
http://127.0.0.1:5000
```

---

## 16. Example API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Check DB connectivity and active grading policy |
| `GET` | `/api/dashboard` | Fetch KPIs, top 5 students, course averages, grade distribution |
| `GET` | `/api/students?q=Aarav` | Search students by name, roll number, or email |
| `POST` | `/api/students` | Add a new student |
| `GET` | `/api/students/1/profile` | View individual student academic profile |
| `POST` | `/api/courses` | Add a new course |
| `DELETE` | `/api/courses/1` | Delete course (returns `409` if marks exist) |
| `POST` | `/api/marks` | Record student marks for a course |
| `GET` | `/api/analytics?threshold=50` | Retrieve SQL analytics and students below threshold |
| `GET` | `/api/reports` | Fetch student-wise performance reports |

Full details: [docs/api_documentation.md](docs/api_documentation.md)

## 17. SQL Query Examples

See [database/queries.sql](database/queries.sql) and [docs/sql_reference.md](docs/sql_reference.md) for 18 documented SQL queries covering `INNER JOIN`, `LEFT JOIN`, `GROUP BY`, `HAVING`, `CASE`, subqueries, aggregate functions, and CRUD operations.

## 18. Screenshots

See the [screenshots/](screenshots/README.md) folder for UI screenshot guidelines and captures.

## 19. Testing Instructions

Run the automated `unittest` suite from the project root:
```powershell
python -m unittest discover -s tests -v
```
Tests cover grading calculations, data-structure helpers, student/course/marks CRUD, referential integrity checks, SQL analytics accuracy, empty-database resilience, invalid IDs, and SQL injection resistance.

## 20. Limitations and Future Improvements

- **Single-user mode**: Role-based authentication (Admin / Faculty / Student login) is not included to keep the project focused and beginner-friendly.
- **Single assessment per student-course pair**: Currently stores one consolidated score per student per course (`UNIQUE(student_id, course_id)`). Supporting multiple exam types (Midterm, Lab, Final) can be added by including `exam_type` in the unique constraint.
- **Future enhancements**: Automated PDF transcript generation, bulk CSV import for marks, and Docker Compose setup for one-command MySQL + Flask launch.
