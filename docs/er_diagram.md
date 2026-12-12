# Entity Relationship Diagram

The database follows **Third Normal Form (3NF)**:
- Student attributes depend solely on `student_id`.
- Course attributes depend solely on `course_id`.
- Assessment scores live in the associative `marks` table keyed by `mark_id` with a composite uniqueness constraint `(student_id, course_id)`.

```mermaid
erDiagram
    STUDENTS ||--o{ MARKS : "has scores"
    COURSES  ||--o{ MARKS : "receives scores"

    STUDENTS {
        int student_id PK "AUTO_INCREMENT"
        varchar(20) roll_number UK "NOT NULL"
        varchar(100) full_name "NOT NULL, INDEXED"
        varchar(120) email UK "NOT NULL"
        varchar(50) department "NOT NULL"
        tinyint semester "CHECK 1..8"
        timestamp created_at
    }

    COURSES {
        int course_id PK "AUTO_INCREMENT"
        varchar(20) course_code UK "NOT NULL"
        varchar(120) course_name "NOT NULL"
        tinyint credits "CHECK 1..10"
        timestamp created_at
    }

    MARKS {
        int mark_id PK "AUTO_INCREMENT"
        int student_id FK "ON DELETE CASCADE"
        int course_id FK "ON DELETE RESTRICT"
        decimal(5,2) marks_obtained "CHECK >= 0"
        decimal(5,2) max_marks "DEFAULT 100.00"
        date exam_date "NOT NULL"
        timestamp created_at
    }
```
