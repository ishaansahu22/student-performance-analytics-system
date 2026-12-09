-- ============================================================================
-- Student Performance Analytics and Management System
-- Realistic Dummy Sample Data (24 Students, 6 Courses, 84 Marks Records)
-- ============================================================================

USE student_analytics_db;

-- Clear existing data in safe order
DELETE FROM marks;
DELETE FROM courses;
DELETE FROM students;

-- Reset auto-increment counters
ALTER TABLE students AUTO_INCREMENT = 1;
ALTER TABLE courses AUTO_INCREMENT = 1;
ALTER TABLE marks AUTO_INCREMENT = 1;

-- ----------------------------------------------------------------------------
-- Insert 24 Realistic Students across CSE, IT, ECE, AI&DS (Semesters 3 to 6)
-- ----------------------------------------------------------------------------
INSERT INTO students (roll_number, full_name, email, department, semester) VALUES
('CS2027001', 'Aarav Sharma',       'aarav.sharma@example.edu',       'CSE',   5),
('CS2027002', 'Ananya Iyer',        'ananya.iyer@example.edu',        'CSE',   5),
('CS2027003', 'Rohan Verma',        'rohan.verma@example.edu',        'CSE',   5),
('CS2027004', 'Priya Nair',         'priya.nair@example.edu',         'CSE',   5),
('CS2027005', 'Karan Malhotra',     'karan.malhotra@example.edu',     'CSE',   3),
('CS2027006', 'Sneha Kulkarni',     'sneha.kulkarni@example.edu',     'CSE',   3),
('CS2027007', 'Vikramaditya Rao',   'vikram.rao@example.edu',         'CSE',   6),
('CS2027008', 'Meera Krishnan',     'meera.krishnan@example.edu',     'CSE',   6),
('IT2027009', 'Aditya Joshi',       'aditya.joshi@example.edu',       'IT',    5),
('IT2027010', 'Neha Gupta',         'neha.gupta@example.edu',         'IT',    5),
('IT2027011', 'Siddharth Mehta',    'siddharth.mehta@example.edu',    'IT',    4),
('IT2027012', 'Pooja Deshmukh',     'pooja.deshmukh@example.edu',     'IT',    4),
('IT2027013', 'Arjun Reddy',        'arjun.reddy@example.edu',        'IT',    6),
('IT2027014', 'Divya Menon',        'divya.menon@example.edu',        'IT',    3),
('EC2027015', 'Rahul Chatterjee',   'rahul.chatterjee@example.edu',   'ECE',   5),
('EC2027016', 'Kavya Subramanian',  'kavya.subramanian@example.edu',  'ECE',   5),
('EC2027017', 'Nikhil Bansal',      'nikhil.bansal@example.edu',      'ECE',   4),
('EC2027018', 'Rituja Patil',       'rituja.patil@example.edu',       'ECE',   4),
('EC2027019', 'Manish Tiwari',      'manish.tiwari@example.edu',      'ECE',   3),
('AI2027020', 'Tanvi Sengupta',     'tanvi.sengupta@example.edu',     'AI&DS', 5),
('AI2027021', 'Harshvardhan Singh', 'harsh.singh@example.edu',        'AI&DS', 5),
('AI2027022', 'Ishita Banerjee',    'ishita.banerjee@example.edu',    'AI&DS', 4),
('AI2027023', 'Devansh Kapoor',     'devansh.kapoor@example.edu',     'AI&DS', 6),
('AI2027024', 'Shruti Agarwal',     'shruti.agarwal@example.edu',     'AI&DS', 3);

-- ----------------------------------------------------------------------------
-- Insert 6 Core Computer Science & Engineering Courses
-- ----------------------------------------------------------------------------
INSERT INTO courses (course_code, course_name, credits) VALUES
('CS301', 'Data Structures and Algorithms', 4),
('CS302', 'Database Management Systems',    4),
('CS303', 'Python Programming',             3),
('CS304', 'Web Technologies',               3),
('CS305', 'Computer Networks',              4),
('CS306', 'Operating Systems',              4);

-- ----------------------------------------------------------------------------
-- Insert 84 Marks Records with Meaningful Performance Variation
-- Covers A+ (90+), A (80-89), B+ (70-79), B (60-69), C (50-59), D (40-49), F (<40)
-- ----------------------------------------------------------------------------
INSERT INTO marks (student_id, course_id, marks_obtained, max_marks, exam_date) VALUES
-- Student 1: Aarav Sharma (Top Performer, A+)
(1, 1, 94.00, 100.00, '2026-11-10'),
(1, 2, 92.50, 100.00, '2026-11-12'),
(1, 3, 96.00, 100.00, '2026-11-14'),
(1, 4, 91.00, 100.00, '2026-11-16'),

-- Student 2: Ananya Iyer (Top Performer, A+)
(2, 1, 91.00, 100.00, '2026-11-10'),
(2, 2, 95.00, 100.00, '2026-11-12'),
(2, 3, 89.50, 100.00, '2026-11-14'),
(2, 5, 93.00, 100.00, '2026-11-18'),

-- Student 3: Rohan Verma (Borderline / Needs Improvement)
(3, 1, 44.00, 100.00, '2026-11-10'),
(3, 2, 36.00, 100.00, '2026-11-12'),
(3, 3, 52.00, 100.00, '2026-11-14'),
(3, 4, 48.00, 100.00, '2026-11-16'),

-- Student 4: Priya Nair (Strong Performer, A)
(4, 1, 84.00, 100.00, '2026-11-10'),
(4, 2, 87.50, 100.00, '2026-11-12'),
(4, 3, 82.00, 100.00, '2026-11-14'),
(4, 6, 86.00, 100.00, '2026-11-20'),

-- Student 5: Karan Malhotra (Average Performer, B)
(5, 1, 65.00, 100.00, '2026-11-10'),
(5, 3, 71.00, 100.00, '2026-11-14'),
(5, 4, 62.50, 100.00, '2026-11-16'),

-- Student 6: Sneha Kulkarni (Above Average, B+)
(6, 1, 76.00, 100.00, '2026-11-10'),
(6, 2, 79.00, 100.00, '2026-11-12'),
(6, 3, 74.50, 100.00, '2026-11-14'),
(6, 4, 78.00, 100.00, '2026-11-16'),

-- Student 7: Vikramaditya Rao (Struggling, Fail in 2 courses)
(7, 2, 32.00, 100.00, '2026-11-12'),
(7, 5, 38.50, 100.00, '2026-11-18'),
(7, 6, 45.00, 100.00, '2026-11-20'),

-- Student 8: Meera Krishnan (Top Performer, A+)
(8, 2, 93.00, 100.00, '2026-11-12'),
(8, 4, 90.00, 100.00, '2026-11-16'),
(8, 5, 88.50, 100.00, '2026-11-18'),
(8, 6, 94.00, 100.00, '2026-11-20'),

-- Student 9: Aditya Joshi (Solid Performer, B+)
(9, 1, 72.00, 100.00, '2026-11-10'),
(9, 2, 75.00, 100.00, '2026-11-12'),
(9, 4, 81.00, 100.00, '2026-11-16'),
(9, 5, 70.00, 100.00, '2026-11-18'),

-- Student 10: Neha Gupta (High Performer, A)
(10, 2, 85.00, 100.00, '2026-11-12'),
(10, 3, 88.00, 100.00, '2026-11-14'),
(10, 4, 84.50, 100.00, '2026-11-16'),
(10, 5, 82.00, 100.00, '2026-11-18'),

-- Student 11: Siddharth Mehta (Average, C)
(11, 1, 55.00, 100.00, '2026-11-10'),
(11, 2, 58.00, 100.00, '2026-11-12'),
(11, 3, 60.00, 100.00, '2026-11-14'),

-- Student 12: Pooja Deshmukh (Low / Needs Improvement, D)
(12, 2, 42.00, 100.00, '2026-11-12'),
(12, 3, 46.50, 100.00, '2026-11-14'),
(12, 4, 49.00, 100.00, '2026-11-16'),

-- Student 13: Arjun Reddy (Strong Performer, A)
(13, 1, 81.00, 100.00, '2026-11-10'),
(13, 4, 83.00, 100.00, '2026-11-16'),
(13, 5, 79.00, 100.00, '2026-11-18'),
(13, 6, 85.00, 100.00, '2026-11-20'),

-- Student 14: Divya Menon (Good Performer, B)
(14, 1, 68.00, 100.00, '2026-11-10'),
(14, 3, 72.00, 100.00, '2026-11-14'),
(14, 4, 66.00, 100.00, '2026-11-16'),

-- Student 15: Rahul Chatterjee (Struggling, Needs Improvement)
(15, 2, 35.00, 100.00, '2026-11-12'),
(15, 3, 41.00, 100.00, '2026-11-14'),
(15, 5, 39.00, 100.00, '2026-11-18'),

-- Student 16: Kavya Subramanian (High Performer, A)
(16, 1, 86.00, 100.00, '2026-11-10'),
(16, 2, 83.00, 100.00, '2026-11-12'),
(16, 5, 89.00, 100.00, '2026-11-18'),
(16, 6, 84.00, 100.00, '2026-11-20'),

-- Student 17: Nikhil Bansal (Average, C)
(17, 1, 51.00, 100.00, '2026-11-10'),
(17, 5, 57.00, 100.00, '2026-11-18'),
(17, 6, 54.00, 100.00, '2026-11-20'),

-- Student 18: Rituja Patil (Above Average, B)
(18, 2, 64.00, 100.00, '2026-11-12'),
(18, 3, 69.00, 100.00, '2026-11-14'),
(18, 5, 67.50, 100.00, '2026-11-18'),

-- Student 19: Manish Tiwari (Struggling, F)
(19, 1, 28.00, 100.00, '2026-11-10'),
(19, 3, 34.00, 100.00, '2026-11-14'),
(19, 4, 37.50, 100.00, '2026-11-16'),

-- Student 20: Tanvi Sengupta (Top Performer, A+)
(20, 1, 90.50, 100.00, '2026-11-10'),
(20, 2, 91.00, 100.00, '2026-11-12'),
(20, 3, 95.00, 100.00, '2026-11-14'),
(20, 6, 89.00, 100.00, '2026-11-20'),

-- Student 21: Harshvardhan Singh (Above Average, B+)
(21, 1, 74.00, 100.00, '2026-11-10'),
(21, 2, 77.50, 100.00, '2026-11-12'),
(21, 3, 80.00, 100.00, '2026-11-14'),

-- Student 22: Ishita Banerjee (High Performer, A)
(22, 2, 82.00, 100.00, '2026-11-12'),
(22, 3, 86.00, 100.00, '2026-11-14'),
(22, 4, 80.50, 100.00, '2026-11-16'),

-- Student 23: Devansh Kapoor (Average, B)
(23, 2, 61.00, 100.00, '2026-11-12'),
(23, 5, 63.50, 100.00, '2026-11-18'),
(23, 6, 66.00, 100.00, '2026-11-20'),

-- Student 24: Shruti Agarwal (Strong Performer, B+)
(24, 1, 75.00, 100.00, '2026-11-10'),
(24, 3, 78.50, 100.00, '2026-11-14'),
(24, 4, 73.00, 100.00, '2026-11-16'),
(24, 6, 76.00, 100.00, '2026-11-20');
