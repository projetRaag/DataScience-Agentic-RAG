PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    level TEXT NOT NULL CHECK (
        level IN ('Beginner', 'Intermediate', 'Advanced')
    ),
    duration_hours INTEGER NOT NULL CHECK (
        duration_hours > 0
    )
);

CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY,
    course_id INTEGER NOT NULL,
    start_date TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity > 0),
    price REAL NOT NULL CHECK (price >= 0),

    FOREIGN KEY (course_id)
        REFERENCES courses(id)
);

CREATE TABLE IF NOT EXISTS enrollments (
    id INTEGER PRIMARY KEY,
    session_id INTEGER NOT NULL,
    student_code TEXT NOT NULL,
    status TEXT NOT NULL CHECK (
        status IN ('Confirmed', 'Pending', 'Cancelled')
    ),
    score REAL CHECK (score BETWEEN 0 AND 100),

    FOREIGN KEY (session_id)
        REFERENCES sessions(id),

    UNIQUE(session_id, student_code)
);