(() => {
  "use strict";

  const state = {
    currentSection: "dashboard",
    students: [],
    courses: [],
    marks: [],
    reports: [],
    gradingPolicy: { pass_percentage: 40, improvement_threshold: 50, scale: [] },
    charts: { course: null, grade: null },
    pendingDeleteAction: null,
  };

  const SECTION_META = {
    dashboard: {
      title: "Dashboard",
      subtitle: "Overview of student enrollment, course scores, and academic standing",
    },
    students: {
      title: "Student Management",
      subtitle: "Add, search, edit, and inspect individual student academic profiles",
    },
    courses: {
      title: "Course Management",
      subtitle: "Manage academic courses, credits, and enrollment overview",
    },
    marks: {
      title: "Marks Management",
      subtitle: "Record marks, compute grades automatically, and monitor pass status",
    },
    analytics: {
      title: "SQL Analytics",
      subtitle: "Aggregated database analytics by course, department, semester, and threshold",
    },
    reports: {
      title: "Performance Reports",
      subtitle: "Generate, filter, print, and export student-wise academic reports",
    },
  };

  // -------------------- Helpers --------------------
  const $ = (id) => document.getElementById(id);

  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function showLoading(visible) {
    $("loadingBar").classList.toggle("hidden", !visible);
  }

  function showToast(message, type = "success") {
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    toast.textContent = message;
    $("toastContainer").appendChild(toast);
    setTimeout(() => toast.remove(), 3800);
  }

  async function apiFetch(url, options = {}) {
    showLoading(true);
    try {
      const response = await fetch(url, {
        headers: { "Content-Type": "application/json", ...(options.headers || {}) },
        ...options,
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(data.error || `Request failed with status ${response.status}`);
      }
      return data;
    } finally {
      showLoading(false);
    }
  }

  function openModal(modalId) {
    $(modalId).classList.remove("hidden");
  }

  function closeModal(modalId) {
    $(modalId).classList.add("hidden");
  }

  function standingBadge(standing) {
    if (standing === "Passing" || standing === "Pass") {
      return `<span class="badge badge-success">${escapeHtml(standing)}</span>`;
    }
    if (standing === "Needs Improvement") {
      return `<span class="badge badge-warning">${escapeHtml(standing)}</span>`;
    }
    if (standing === "Fail") {
      return `<span class="badge badge-danger">Fail</span>`;
    }
    return `<span class="badge badge-neutral">${escapeHtml(standing)}</span>`;
  }

  function gradeBadge(grade) {
    if (grade === "A+" || grade === "A") {
      return `<span class="badge badge-success">${escapeHtml(grade)}</span>`;
    }
    if (grade === "F") {
      return `<span class="badge badge-danger">${escapeHtml(grade)}</span>`;
    }
    return `<span class="badge badge-neutral">${escapeHtml(grade)}</span>`;
  }

  function computeLocalGrade(percentage) {
    const scale = state.gradingPolicy.scale || [];
    for (const item of scale) {
      if (percentage >= item.min_percentage) return item.grade;
    }
    if (percentage >= 90) return "A+";
    if (percentage >= 80) return "A";
    if (percentage >= 70) return "B+";
    if (percentage >= 60) return "B";
    if (percentage >= 50) return "C";
    if (percentage >= 40) return "D";
    return "F";
  }

  // -------------------- Navigation --------------------
  function switchSection(sectionName) {
    state.currentSection = sectionName;
    document.querySelectorAll(".nav-item").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.section === sectionName);
    });
    document.querySelectorAll(".page-section").forEach((sec) => {
      sec.classList.toggle("active", sec.id === `section-${sectionName}`);
    });
    const meta = SECTION_META[sectionName] || SECTION_META.dashboard;
    $("pageTitle").textContent = meta.title;
    $("pageSubtitle").textContent = meta.subtitle;
    $("sidebar").classList.remove("open");
    loadCurrentSection();
  }

  async function loadCurrentSection() {
    try {
      if (state.currentSection === "dashboard") await loadDashboard();
      if (state.currentSection === "students") await loadStudents();
      if (state.currentSection === "courses") await loadCourses();
      if (state.currentSection === "marks") await loadMarks();
      if (state.currentSection === "analytics") await loadAnalytics();
      if (state.currentSection === "reports") await loadReports();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  // -------------------- Health --------------------
  async function checkHealth() {
    try {
      const data = await apiFetch("/api/health");
      state.gradingPolicy = data.grading_policy || state.gradingPolicy;
      const backend = (data.database?.backend || "mysql").toUpperCase();
      $("dbStatusText").textContent = `${backend} Connected`;
      $("dbStatusBadge").querySelector(".status-dot").classList.remove("offline");
      $("gradingPolicyNote").textContent =
        `Pass >= ${state.gradingPolicy.pass_percentage}% | Improv < ${state.gradingPolicy.improvement_threshold}%`;
    } catch (err) {
      $("dbStatusText").textContent = "DB Disconnected";
      $("dbStatusBadge").querySelector(".status-dot").classList.add("offline");
      showToast(err.message, "error");
    }
  }

  // -------------------- Dashboard --------------------
  async function loadDashboard() {
    const data = await apiFetch("/api/dashboard");
    const k = data.kpis;
    $("kpiTotalStudents").textContent = k.total_students;
    $("kpiTotalCourses").textContent = k.total_courses;
    $("kpiAvgMarks").textContent = `${k.average_marks}%`;
    $("kpiAssessmentsCount").textContent = `${k.total_assessments} recorded assessments`;
    $("kpiPassingStudents").textContent = k.students_passing;
    $("kpiNeedsImprovement").textContent = k.students_needing_improvement;

    renderTopStudentsRows("dashboardTopStudentsBody", data.top_students || []);
    renderCourseChart(data.course_performance || []);
    renderGradeChart(data.grade_distribution || []);
  }

  function renderTopStudentsRows(tbodyId, rows) {
    const tbody = $(tbodyId);
    if (!rows.length) {
      tbody.innerHTML = `<tr><td colspan="8" class="empty-cell">No student marks recorded yet.</td></tr>`;
      return;
    }
    tbody.innerHTML = rows
      .map(
        (s, idx) => `
      <tr>
        <td>#${idx + 1}</td>
        <td>${escapeHtml(s.roll_number)}</td>
        <td>${escapeHtml(s.full_name)}</td>
        <td>${escapeHtml(s.department)}</td>
        <td>Sem ${escapeHtml(s.semester)}</td>
        <td>${escapeHtml(s.courses_taken)}</td>
        <td><strong>${escapeHtml(s.average_percentage)}%</strong></td>
        <td>${gradeBadge(s.overall_grade)}</td>
      </tr>`
      )
      .join("");
  }

  function renderFallbackBars(containerId, items, labelKey, valueKey, suffix = "%") {
    const el = $(containerId);
    el.classList.remove("hidden");
    const maxVal = Math.max(...items.map((i) => Number(i[valueKey]) || 0), 1);
    el.innerHTML = items
      .map((item) => {
        const val = Number(item[valueKey]) || 0;
        const width = suffix === "%" ? Math.min(100, val) : Math.round((val / maxVal) * 100);
        return `
        <div class="fallback-bar-row">
          <span>${escapeHtml(item[labelKey])}</span>
          <div class="fallback-track"><div class="fallback-fill" style="width:${width}%"></div></div>
          <strong>${escapeHtml(val)}${suffix}</strong>
        </div>`;
      })
      .join("");
  }

  function renderCourseChart(courses) {
    const canvas = $("courseChart");
    const fallback = $("courseChartFallback");
    if (typeof Chart === "undefined") {
      canvas.classList.add("hidden");
      renderFallbackBars("courseChartFallback", courses, "course_code", "average_percentage", "%");
      return;
    }
    canvas.classList.remove("hidden");
    fallback.classList.add("hidden");
    if (state.charts.course) state.charts.course.destroy();
    state.charts.course = new Chart(canvas, {
      type: "bar",
      data: {
        labels: courses.map((c) => c.course_code),
        datasets: [
          {
            label: "Average Score (%)",
            data: courses.map((c) => c.average_percentage),
            backgroundColor: "#2563eb",
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: { y: { beginAtZero: true, max: 100 } },
      },
    });
  }

  function renderGradeChart(grades) {
    const canvas = $("gradeChart");
    const fallback = $("gradeChartFallback");
    if (typeof Chart === "undefined") {
      canvas.classList.add("hidden");
      renderFallbackBars("gradeChartFallback", grades, "grade", "count", "");
      return;
    }
    canvas.classList.remove("hidden");
    fallback.classList.add("hidden");
    if (state.charts.grade) state.charts.grade.destroy();
    state.charts.grade = new Chart(canvas, {
      type: "doughnut",
      data: {
        labels: grades.map((g) => g.grade),
        datasets: [
          {
            data: grades.map((g) => g.count),
            backgroundColor: ["#059669", "#10b981", "#2563eb", "#3b82f6", "#f59e0b", "#fb923c", "#dc2626"],
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
      },
    });
  }

  // -------------------- Students --------------------
  async function loadStudents() {
    const q = encodeURIComponent($("studentSearchInput").value.trim());
    const dept = encodeURIComponent($("studentDeptFilter").value);
    const sem = encodeURIComponent($("studentSemFilter").value);
    const data = await apiFetch(`/api/students?q=${q}&department=${dept}&semester=${sem}`);
    state.students = data.students || [];
    const tbody = $("studentsTableBody");
    if (!state.students.length) {
      tbody.innerHTML = `<tr><td colspan="8" class="empty-cell">No matching students found.</td></tr>`;
      return;
    }
    tbody.innerHTML = state.students
      .map(
        (s) => `
      <tr>
        <td><strong>${escapeHtml(s.roll_number)}</strong></td>
        <td>${escapeHtml(s.full_name)}</td>
        <td>${escapeHtml(s.email)}</td>
        <td>${escapeHtml(s.department)}</td>
        <td>Sem ${escapeHtml(s.semester)}</td>
        <td>${escapeHtml(s.courses_taken)}</td>
        <td>${escapeHtml(s.average_percentage)}%</td>
        <td>
          <div class="btn-group">
            <button class="btn btn-secondary btn-sm" data-action="view-profile" data-id="${s.student_id}">Profile</button>
            <button class="btn btn-secondary btn-sm" data-action="edit-student" data-id="${s.student_id}">Edit</button>
            <button class="btn btn-danger btn-sm" data-action="delete-student" data-id="${s.student_id}" data-name="${escapeHtml(s.full_name)}">Delete</button>
          </div>
        </td>
      </tr>`
      )
      .join("");
  }

  function openStudentModal(student = null) {
    $("studentModalTitle").textContent = student ? "Edit Student" : "Add Student";
    $("studentIdField").value = student ? student.student_id : "";
    $("studentRollField").value = student ? student.roll_number : "";
    $("studentNameField").value = student ? student.full_name : "";
    $("studentEmailField").value = student ? student.email : "";
    $("studentDeptField").value = student ? student.department : "CSE";
    $("studentSemField").value = student ? student.semester : 5;
    openModal("studentModal");
  }

  async function submitStudentForm(event) {
    event.preventDefault();
    const id = $("studentIdField").value;
    const payload = {
      roll_number: $("studentRollField").value.trim(),
      full_name: $("studentNameField").value.trim(),
      email: $("studentEmailField").value.trim(),
      department: $("studentDeptField").value,
      semester: Number($("studentSemField").value),
    };
    try {
      if (id) {
        await apiFetch(`/api/students/${id}`, { method: "PUT", body: JSON.stringify(payload) });
        showToast("Student updated successfully.");
      } else {
        await apiFetch("/api/students", { method: "POST", body: JSON.stringify(payload) });
        showToast("Student added successfully.");
      }
      closeModal("studentModal");
      await loadStudents();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  async function viewStudentProfile(studentId) {
    try {
      const data = await apiFetch(`/api/students/${studentId}/profile`);
      const { student, summary, marks } = data;
      $("profileModalTitle").textContent = `${student.full_name} (${student.roll_number})`;
      const marksRows = marks.length
        ? marks
            .map(
              (m) => `
          <tr>
            <td>${escapeHtml(m.course_code)}</td>
            <td>${escapeHtml(m.course_name)}</td>
            <td>${escapeHtml(m.marks_obtained)} / ${escapeHtml(m.max_marks)}</td>
            <td>${escapeHtml(m.percentage)}%</td>
            <td>${gradeBadge(m.grade)}</td>
            <td>${standingBadge(m.status)}</td>
          </tr>`
            )
            .join("")
        : `<tr><td colspan="6" class="empty-cell">No marks recorded for this student yet.</td></tr>`;

      $("profileModalBody").innerHTML = `
        <div class="kpi-grid" style="margin-bottom:1rem;">
          <div class="kpi-card"><span class="kpi-label">Department</span><strong>${escapeHtml(student.department)} (Sem ${escapeHtml(student.semester)})</strong><span class="kpi-meta">${escapeHtml(student.email)}</span></div>
          <div class="kpi-card"><span class="kpi-label">Average Score</span><strong>${escapeHtml(summary.average_percentage)}%</strong><span class="kpi-meta">Grade: ${escapeHtml(summary.overall_grade)}</span></div>
          <div class="kpi-card"><span class="kpi-label">Academic Standing</span><div>${standingBadge(summary.academic_standing)}</div><span class="kpi-meta">${summary.courses_passed} passed / ${summary.courses_failed} failed</span></div>
        </div>
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr><th>Code</th><th>Course</th><th>Score</th><th>Percentage</th><th>Grade</th><th>Status</th></tr>
            </thead>
            <tbody>${marksRows}</tbody>
          </table>
        </div>`;
      openModal("profileModal");
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  // -------------------- Courses --------------------
  async function loadCourses() {
    const q = encodeURIComponent($("courseSearchInput").value.trim());
    const data = await apiFetch(`/api/courses?q=${q}`);
    state.courses = data.courses || [];
    const tbody = $("coursesTableBody");
    if (!state.courses.length) {
      tbody.innerHTML = `<tr><td colspan="6" class="empty-cell">No courses found.</td></tr>`;
      return;
    }
    tbody.innerHTML = state.courses
      .map(
        (c) => `
      <tr>
        <td><strong>${escapeHtml(c.course_code)}</strong></td>
        <td>${escapeHtml(c.course_name)}</td>
        <td>${escapeHtml(c.credits)}</td>
        <td>${escapeHtml(c.enrolled_students)}</td>
        <td>${escapeHtml(c.average_percentage)}%</td>
        <td>
          <div class="btn-group">
            <button class="btn btn-secondary btn-sm" data-action="edit-course" data-id="${c.course_id}">Edit</button>
            <button class="btn btn-danger btn-sm" data-action="delete-course" data-id="${c.course_id}" data-name="${escapeHtml(c.course_code)}">Delete</button>
          </div>
        </td>
      </tr>`
      )
      .join("");
  }

  function openCourseModal(course = null) {
    $("courseModalTitle").textContent = course ? "Edit Course" : "Add Course";
    $("courseIdField").value = course ? course.course_id : "";
    $("courseCodeField").value = course ? course.course_code : "";
    $("courseNameField").value = course ? course.course_name : "";
    $("courseCreditsField").value = course ? course.credits : 4;
    openModal("courseModal");
  }

  async function submitCourseForm(event) {
    event.preventDefault();
    const id = $("courseIdField").value;
    const payload = {
      course_code: $("courseCodeField").value.trim(),
      course_name: $("courseNameField").value.trim(),
      credits: Number($("courseCreditsField").value),
    };
    try {
      if (id) {
        await apiFetch(`/api/courses/${id}`, { method: "PUT", body: JSON.stringify(payload) });
        showToast("Course updated successfully.");
      } else {
        await apiFetch("/api/courses", { method: "POST", body: JSON.stringify(payload) });
        showToast("Course added successfully.");
      }
      closeModal("courseModal");
      await loadCourses();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  // -------------------- Marks --------------------
  async function ensureDropdownData() {
    const [studentsRes, coursesRes] = await Promise.all([
      apiFetch("/api/students"),
      apiFetch("/api/courses"),
    ]);
    state.students = studentsRes.students || [];
    state.courses = coursesRes.courses || [];

    const courseFilter = $("marksCourseFilter");
    const prevFilter = courseFilter.value;
    courseFilter.innerHTML =
      `<option value="">All Courses</option>` +
      state.courses
        .map((c) => `<option value="${c.course_id}">${escapeHtml(c.course_code)} - ${escapeHtml(c.course_name)}</option>`)
        .join("");
    courseFilter.value = prevFilter;
  }

  async function loadMarks() {
    await ensureDropdownData();
    const q = encodeURIComponent($("marksSearchInput").value.trim());
    const courseId = encodeURIComponent($("marksCourseFilter").value);
    const data = await apiFetch(`/api/marks?q=${q}&course_id=${courseId}`);
    state.marks = data.marks || [];
    const tbody = $("marksTableBody");
    if (!state.marks.length) {
      tbody.innerHTML = `<tr><td colspan="9" class="empty-cell">No marks records found.</td></tr>`;
      return;
    }
    tbody.innerHTML = state.marks
      .map(
        (m) => `
      <tr>
        <td>${escapeHtml(m.roll_number)}</td>
        <td>${escapeHtml(m.student_name)}</td>
        <td>${escapeHtml(m.course_code)} - ${escapeHtml(m.course_name)}</td>
        <td>${escapeHtml(m.marks_obtained)} / ${escapeHtml(m.max_marks)}</td>
        <td><strong>${escapeHtml(m.percentage)}%</strong></td>
        <td>${gradeBadge(m.grade)}</td>
        <td>${standingBadge(m.status)}</td>
        <td>${escapeHtml(m.exam_date)}</td>
        <td>
          <div class="btn-group">
            <button class="btn btn-secondary btn-sm" data-action="edit-mark" data-id="${m.mark_id}">Edit</button>
            <button class="btn btn-danger btn-sm" data-action="delete-mark" data-id="${m.mark_id}">Delete</button>
          </div>
        </td>
      </tr>`
      )
      .join("");
  }

  function updateMarksPreview() {
    const obtained = Number($("markObtainedField").value);
    const maxMarks = Number($("markMaxField").value);
    if (!maxMarks || maxMarks <= 0 || Number.isNaN(obtained) || obtained < 0 || obtained > maxMarks) {
      $("markLivePreview").textContent = "Invalid score range";
      return;
    }
    const pct = Math.round((obtained * 10000) / maxMarks) / 100;
    const grade = computeLocalGrade(pct);
    $("markLivePreview").textContent = `${pct}% | Grade ${grade}`;
  }

  async function openMarksModal(mark = null) {
    if (!state.students.length || !state.courses.length) {
      await ensureDropdownData();
    }
    $("markStudentField").innerHTML = state.students
      .map((s) => `<option value="${s.student_id}">${escapeHtml(s.roll_number)} - ${escapeHtml(s.full_name)}</option>`)
      .join("");
    $("markCourseField").innerHTML = state.courses
      .map((c) => `<option value="${c.course_id}">${escapeHtml(c.course_code)} - ${escapeHtml(c.course_name)}</option>`)
      .join("");

    $("marksModalTitle").textContent = mark ? "Update Marks" : "Add Marks";
    $("markIdField").value = mark ? mark.mark_id : "";
    $("markStudentField").disabled = Boolean(mark);
    $("markCourseField").disabled = Boolean(mark);

    if (mark) {
      $("markStudentField").value = mark.student_id;
      $("markCourseField").value = mark.course_id;
      $("markObtainedField").value = mark.marks_obtained;
      $("markMaxField").value = mark.max_marks;
      $("markDateField").value = mark.exam_date;
    } else {
      $("markObtainedField").value = "";
      $("markMaxField").value = 100;
      $("markDateField").value = new Date().toISOString().slice(0, 10);
    }
    updateMarksPreview();
    openModal("marksModal");
  }

  async function submitMarksForm(event) {
    event.preventDefault();
    const id = $("markIdField").value;
    const payload = {
      student_id: Number($("markStudentField").value),
      course_id: Number($("markCourseField").value),
      marks_obtained: Number($("markObtainedField").value),
      max_marks: Number($("markMaxField").value),
      exam_date: $("markDateField").value,
    };
    try {
      if (id) {
        await apiFetch(`/api/marks/${id}`, { method: "PUT", body: JSON.stringify(payload) });
        showToast("Marks updated successfully.");
      } else {
        await apiFetch("/api/marks", { method: "POST", body: JSON.stringify(payload) });
        showToast("Marks added successfully.");
      }
      closeModal("marksModal");
      await loadMarks();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  // -------------------- Analytics --------------------
  async function loadAnalytics() {
    const threshold = encodeURIComponent($("thresholdInput").value || 50);
    const data = await apiFetch(`/api/analytics?threshold=${threshold}&top_n=5`);

    const below = data.students_below_threshold || [];
    $("belowThresholdBody").innerHTML = below.length
      ? below
          .map(
            (s) => `
        <tr>
          <td>${escapeHtml(s.roll_number)}</td>
          <td>${escapeHtml(s.full_name)}</td>
          <td>${escapeHtml(s.department)}</td>
          <td>Sem ${escapeHtml(s.semester)}</td>
          <td>${escapeHtml(s.courses_taken)}</td>
          <td><strong>${escapeHtml(s.average_percentage)}%</strong></td>
          <td>${gradeBadge(s.overall_grade)}</td>
        </tr>`
          )
          .join("")
      : `<tr><td colspan="7" class="empty-cell">No students found below ${escapeHtml(data.threshold)}%.</td></tr>`;

    const courses = data.course_analytics || [];
    $("courseAnalyticsBody").innerHTML = courses.length
      ? courses
          .map(
            (c) => `
        <tr>
          <td><strong>${escapeHtml(c.course_code)}</strong></td>
          <td>${escapeHtml(c.course_name)}</td>
          <td>${escapeHtml(c.enrolled_students)}</td>
          <td>${escapeHtml(c.average_percentage)}%</td>
          <td>${escapeHtml(c.highest_percentage)}%</td>
          <td>${escapeHtml(c.lowest_percentage)}%</td>
          <td>${escapeHtml(c.pass_count)}</td>
          <td><strong>${escapeHtml(c.pass_percentage)}%</strong></td>
        </tr>`
          )
          .join("")
      : `<tr><td colspan="8" class="empty-cell">No course analytics available.</td></tr>`;

    const depts = data.department_statistics || [];
    $("deptStatsBody").innerHTML = depts.length
      ? depts
          .map(
            (d) => `
        <tr>
          <td><strong>${escapeHtml(d.department)}</strong></td>
          <td>${escapeHtml(d.total_students)}</td>
          <td>${escapeHtml(d.total_assessments)}</td>
          <td>${escapeHtml(d.average_percentage)}%</td>
          <td>${escapeHtml(d.pass_percentage)}%</td>
        </tr>`
          )
          .join("")
      : `<tr><td colspan="5" class="empty-cell">No department data.</td></tr>`;

    const sems = data.semester_statistics || [];
    $("semStatsBody").innerHTML = sems.length
      ? sems
          .map(
            (s) => `
        <tr>
          <td>Semester ${escapeHtml(s.semester)}</td>
          <td>${escapeHtml(s.total_students)}</td>
          <td>${escapeHtml(s.total_assessments)}</td>
          <td>${escapeHtml(s.average_percentage)}%</td>
          <td>${escapeHtml(s.highest_percentage)}%</td>
          <td>${escapeHtml(s.lowest_percentage)}%</td>
        </tr>`
          )
          .join("")
      : `<tr><td colspan="6" class="empty-cell">No semester data.</td></tr>`;
  }

  // -------------------- Reports --------------------
  async function loadReports() {
    const q = encodeURIComponent($("reportSearchInput").value.trim());
    const dept = encodeURIComponent($("reportDeptFilter").value);
    const sem = encodeURIComponent($("reportSemFilter").value);
    const data = await apiFetch(`/api/reports?q=${q}&department=${dept}&semester=${sem}`);
    state.reports = data.reports || [];
    const container = $("reportsList");
    if (!state.reports.length) {
      container.innerHTML = `<div class="card"><p class="muted">No student reports match your filter criteria.</p></div>`;
      return;
    }

    container.innerHTML = state.reports
      .map((r) => {
        const rows = (r.course_marks || []).length
          ? r.course_marks
              .map(
                (m) => `
            <tr>
              <td>${escapeHtml(m.course_code)}</td>
              <td>${escapeHtml(m.course_name)}</td>
              <td>${escapeHtml(m.marks_obtained)}/${escapeHtml(m.max_marks)}</td>
              <td>${escapeHtml(m.percentage)}%</td>
              <td>${gradeBadge(m.grade)}</td>
            </tr>`
              )
              .join("")
          : `<tr><td colspan="5" class="empty-cell">No course marks recorded.</td></tr>`;

        return `
        <article class="report-card">
          <div class="report-header">
            <div>
              <h4>${escapeHtml(r.full_name)}</h4>
              <p class="report-meta">${escapeHtml(r.roll_number)} &bull; ${escapeHtml(r.department)} &bull; Semester ${escapeHtml(r.semester)}</p>
            </div>
            ${standingBadge(r.academic_standing)}
          </div>
          <div class="report-stats">
            <span>Courses: <strong>${escapeHtml(r.courses_taken)}</strong></span>
            <span>Average: <strong>${escapeHtml(r.average_percentage)}%</strong></span>
            <span>Overall Grade: <strong>${escapeHtml(r.overall_grade)}</strong></span>
            <span>Passed/Failed: <strong>${escapeHtml(r.courses_passed)}/${escapeHtml(r.courses_failed)}</strong></span>
          </div>
          <div class="table-responsive">
            <table class="data-table">
              <thead>
                <tr><th>Code</th><th>Course</th><th>Score</th><th>%</th><th>Grade</th></tr>
              </thead>
              <tbody>${rows}</tbody>
            </table>
          </div>
        </article>`;
      })
      .join("");
  }

  function exportReportsCsv() {
    if (!state.reports.length) {
      showToast("No report rows to export.", "error");
      return;
    }
    const headers = [
      "Roll Number",
      "Full Name",
      "Department",
      "Semester",
      "Courses Taken",
      "Average Percentage",
      "Overall Grade",
      "Academic Standing",
    ];
    const csvLines = [headers.join(",")];
    for (const r of state.reports) {
      const vals = [
        r.roll_number,
        r.full_name,
        r.department,
        r.semester,
        r.courses_taken,
        r.average_percentage,
        r.overall_grade,
        r.academic_standing,
      ].map((v) => `"${String(v ?? "").replace(/"/g, '""')}"`);
      csvLines.push(vals.join(","));
    }
    const blob = new Blob([csvLines.join("\n")], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "student_performance_reports.csv";
    link.click();
    URL.revokeObjectURL(url);
    showToast("CSV report exported.");
  }

  // -------------------- Confirmation & Delegated Actions --------------------
  function requestDelete(message, onConfirm) {
    $("confirmMessage").textContent = message;
    state.pendingDeleteAction = onConfirm;
    openModal("confirmModal");
  }

  function wireEvents() {
    document.querySelectorAll(".nav-item").forEach((btn) => {
      btn.addEventListener("click", () => switchSection(btn.dataset.section));
    });

    document.querySelectorAll("[data-jump]").forEach((btn) => {
      btn.addEventListener("click", () => switchSection(btn.dataset.jump));
    });

    document.querySelectorAll("[data-close-modal]").forEach((btn) => {
      btn.addEventListener("click", () => closeModal(btn.dataset.closeModal));
    });

    $("menuToggle").addEventListener("click", () => $("sidebar").classList.toggle("open"));
    $("refreshBtn").addEventListener("click", loadCurrentSection);

    // Student filters & form
    $("studentSearchInput").addEventListener("input", loadStudents);
    $("studentDeptFilter").addEventListener("change", loadStudents);
    $("studentSemFilter").addEventListener("change", loadStudents);
    $("addStudentBtn").addEventListener("click", () => openStudentModal());
    $("studentForm").addEventListener("submit", submitStudentForm);

    // Course filters & form
    $("courseSearchInput").addEventListener("input", loadCourses);
    $("addCourseBtn").addEventListener("click", () => openCourseModal());
    $("courseForm").addEventListener("submit", submitCourseForm);

    // Marks filters & form
    $("marksSearchInput").addEventListener("input", loadMarks);
    $("marksCourseFilter").addEventListener("change", loadMarks);
    $("addMarkBtn").addEventListener("click", () => openMarksModal());
    $("markObtainedField").addEventListener("input", updateMarksPreview);
    $("markMaxField").addEventListener("input", updateMarksPreview);
    $("marksForm").addEventListener("submit", submitMarksForm);

    // Analytics & Reports
    $("applyThresholdBtn").addEventListener("click", loadAnalytics);
    $("reportSearchInput").addEventListener("input", loadReports);
    $("reportDeptFilter").addEventListener("change", loadReports);
    $("reportSemFilter").addEventListener("change", loadReports);
    $("exportCsvBtn").addEventListener("click", exportReportsCsv);
    $("printReportBtn").addEventListener("click", () => window.print());

    // Delete confirm button
    $("confirmDeleteBtn").addEventListener("click", async () => {
      if (!state.pendingDeleteAction) return;
      const fn = state.pendingDeleteAction;
      state.pendingDeleteAction = null;
      closeModal("confirmModal");
      await fn();
    });

    // Delegated table action buttons
    document.body.addEventListener("click", (event) => {
      const btn = event.target.closest("[data-action]");
      if (!btn) return;
      const action = btn.dataset.action;
      const id = Number(btn.dataset.id);

      if (action === "view-profile") viewStudentProfile(id);
      if (action === "edit-student") {
        const student = state.students.find((s) => s.student_id === id);
        if (student) openStudentModal(student);
      }
      if (action === "delete-student") {
        requestDelete(`Delete student "${btn.dataset.name}" and all their marks?`, async () => {
          try {
            await apiFetch(`/api/students/${id}`, { method: "DELETE" });
            showToast("Student deleted.");
            await loadStudents();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      }
      if (action === "edit-course") {
        const course = state.courses.find((c) => c.course_id === id);
        if (course) openCourseModal(course);
      }
      if (action === "delete-course") {
        requestDelete(`Delete course "${btn.dataset.name}"? (Blocked if marks exist)`, async () => {
          try {
            await apiFetch(`/api/courses/${id}`, { method: "DELETE" });
            showToast("Course deleted.");
            await loadCourses();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      }
      if (action === "edit-mark") {
        const mark = state.marks.find((m) => m.mark_id === id);
        if (mark) openMarksModal(mark);
      }
      if (action === "delete-mark") {
        requestDelete("Delete this mark record?", async () => {
          try {
            await apiFetch(`/api/marks/${id}`, { method: "DELETE" });
            showToast("Mark record deleted.");
            await loadMarks();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      }
    });
  }

  document.addEventListener("DOMContentLoaded", async () => {
    wireEvents();
    await checkHealth();
    await loadDashboard();
  });
})();
