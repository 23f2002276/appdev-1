CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    role TEXT NOT NULL CHECK(role IN ('admin', 'examiner', 'student')),
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    phone TEXT NOT NULL DEFAULT '',
    department TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL CHECK(status IN ('pending', 'active', 'inactive')),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE COLLATE NOCASE,
    name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active', 'inactive', 'archived'))
);
CREATE TABLE IF NOT EXISTS examinations (
    id INTEGER PRIMARY KEY,
    course_id INTEGER NOT NULL REFERENCES courses(id),
    name TEXT NOT NULL,
    exam_type TEXT NOT NULL CHECK(exam_type IN ('Viva', 'Practical', 'Project Demo', 'Assessment')),
    duration INTEGER NOT NULL CHECK(duration > 0),
    max_marks REAL NOT NULL CHECK(max_marks > 0),
    slot_start TEXT NOT NULL,
    slot_end TEXT NOT NULL,
    booking_start TEXT NOT NULL,
    booking_end TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft' CHECK(status IN ('draft','slot_creation','booking_open','closed','completed','archived')),
    results_published INTEGER NOT NULL DEFAULT 0 CHECK(results_published IN (0,1)),
    description TEXT NOT NULL DEFAULT '',
    CHECK(slot_start <= slot_end AND slot_end < booking_start AND booking_start <= booking_end)
);
CREATE TABLE IF NOT EXISTS assignments (
    exam_id INTEGER NOT NULL REFERENCES examinations(id),
    examiner_id INTEGER NOT NULL REFERENCES users(id),
    PRIMARY KEY (exam_id, examiner_id)
);
CREATE TABLE IF NOT EXISTS rubrics (
    id INTEGER PRIMARY KEY,
    exam_id INTEGER NOT NULL REFERENCES examinations(id),
    name TEXT NOT NULL,
    max_marks REAL NOT NULL CHECK(max_marks > 0),
    weight REAL NOT NULL CHECK(weight > 0 AND weight <= 100),
    description TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS slots (
    id INTEGER PRIMARY KEY,
    exam_id INTEGER NOT NULL REFERENCES examinations(id),
    examiner_id INTEGER NOT NULL REFERENCES users(id),
    start_at TEXT NOT NULL,
    end_at TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK(capacity > 0),
    location TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'available' CHECK(status IN ('available','cancelled')),
    CHECK(start_at < end_at)
);
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES users(id),
    exam_id INTEGER NOT NULL REFERENCES examinations(id),
    slot_id INTEGER NOT NULL REFERENCES slots(id),
    booked_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'booked' CHECK(status IN ('booked','cancelled','completed'))
);
CREATE UNIQUE INDEX IF NOT EXISTS one_active_booking ON bookings(student_id, exam_id)
    WHERE status IN ('booked','completed');
CREATE INDEX IF NOT EXISTS slot_bookings ON bookings(slot_id, status);
CREATE INDEX IF NOT EXISTS examiner_slots ON slots(examiner_id, start_at, end_at);
CREATE TABLE IF NOT EXISTS booking_events (
    id INTEGER PRIMARY KEY,
    booking_id INTEGER NOT NULL REFERENCES bookings(id),
    actor_id INTEGER NOT NULL REFERENCES users(id),
    action TEXT NOT NULL,
    old_slot_id INTEGER REFERENCES slots(id),
    new_slot_id INTEGER REFERENCES slots(id),
    reason TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS evaluations (
    id INTEGER PRIMARY KEY,
    booking_id INTEGER NOT NULL UNIQUE REFERENCES bookings(id),
    examiner_id INTEGER NOT NULL REFERENCES users(id),
    total REAL NOT NULL CHECK(total >= 0),
    remarks TEXT NOT NULL DEFAULT '',
    submitted_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS scores (
    evaluation_id INTEGER NOT NULL REFERENCES evaluations(id),
    rubric_id INTEGER NOT NULL REFERENCES rubrics(id),
    marks REAL NOT NULL CHECK(marks >= 0),
    PRIMARY KEY (evaluation_id, rubric_id)
);
