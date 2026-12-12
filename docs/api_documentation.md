# API Documentation

Base URL: `http://127.0.0.1:5000`

All `/api/*` endpoints accept and return `application/json`. Error responses return `{ "error": "<message>" }` with an appropriate HTTP status code (`400`, `404`, `409`, `503`).

---

## Health & Configuration

### `GET /api/health`
Returns database connectivity status and grading thresholds.

### `GET /api/grading-policy`
Returns the configured `pass_percentage`, `improvement_threshold`, and letter grade scale.

---

## Students (`/api/students`)

### `GET /api/students`
Query parameters:
- `q` (optional): Filter by full name, roll number, or email
- `department` (optional): Exact department match (`CSE`, `IT`, `ECE`, `AI&DS`)
- `semester` (optional): Integer `1`–`8`

### `POST /api/students`
Request body:
```json
{
  "roll_number": "CS2027025",
  "full_name": "Riya Sharma",
  "email": "riya.sharma@example.edu",
  "department": "CSE",
  "semester": 5
}
```
Returns `201 Created`.

### `GET /api/students/<student_id>`
Returns a single student object or `404`.

### `PUT /api/students/<student_id>`
Updates an existing student record.

### `DELETE /api/students/<student_id>`
Deletes a student and cascades to their marks (`ON DELETE CASCADE`).

### `GET /api/students/<student_id>/profile`
Returns student metadata, calculated academic summary (`average_percentage`, `overall_grade`, `academic_standing`), and course-by-course marks.

---

## Courses (`/api/courses`)

### `GET /api/courses`
Optional query param `q` searches course code and course name.

### `POST /api/courses`
```json
{
  "course_code": "CS307",
  "course_name": "Software Engineering",
  "credits": 4
}
```

### `PUT /api/courses/<course_id>`
Updates course code, name, or credits.

### `DELETE /api/courses/<course_id>`
Deletes a course only if no marks records reference it; otherwise returns `409 Conflict`.

---

## Marks (`/api/marks`)

### `GET /api/marks`
Optional query parameters: `student_id`, `course_id`, `q`.

### `POST /api/marks`
```json
{
  "student_id": 1,
  "course_id": 5,
  "marks_obtained": 86.5,
  "max_marks": 100,
  "exam_date": "2026-12-01"
}
```
Automatically enriches the response with `percentage`, `grade`, and `status` (`Pass`/`Fail`).

### `PUT /api/marks/<mark_id>`
Updates `marks_obtained`, `max_marks`, and `exam_date`.

### `DELETE /api/marks/<mark_id>`
Deletes a mark record.

---

## Analytics & Reports

- `GET /api/dashboard` — Dashboard KPIs, top 5 students, course averages, grade distribution
- `GET /api/analytics?threshold=50&top_n=5` — Full SQL analytics suite
- `GET /api/analytics/courses` — Average, highest, lowest, and pass percentage per course
- `GET /api/analytics/top-students?limit=5` — Top N students by average percentage
- `GET /api/analytics/below-threshold?threshold=50` — Students averaging below threshold
- `GET /api/analytics/departments` — Department-level metrics
- `GET /api/analytics/semesters` — Semester-level metrics
- `GET /api/analytics/grades` — Grade counts across `A+` through `F`
- `GET /api/reports?q=&department=&semester=` — Student-wise performance reports
