CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY NOT NULL,
    code TEXT NOT NULL UNIQUE,
    department TEXT NOT NULL,
    course_number INTEGER NOT NULL,
    suffix TEXT NOT NULL,
    campus TEXT NOT NULL,
    title TEXT,
    credits REAL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS sections (
    id INTEGER PRIMARY KEY,
    course_id INTEGER NOT NULL,
    section_number INTEGER NOT NULL,
    status TEXT,
    perm_count INTEGER,
    seats_filled INTEGER,
    seats_total INTEGER,
    FOREIGN KEY(course_id) REFERENCES courses(id),
    UNIQUE(course_id, section_number)
);

CREATE TABLE IF NOT EXISTS course_areas (
    course_id INTEGER NOT NULL,
    area TEXT NOT NULL,
    PRIMARY KEY (course_id, area),
    FOREIGN KEY(course_id) REFERENCES courses(id)
);

CREATE TABLE IF NOT EXISTS meetings (
    id INTEGER PRIMARY KEY,
    section_id INTEGER NOT NULL,
    weekdays TEXT,
    locations TEXT,
    start_time INTEGER,
    end_time INTEGER,
    FOREIGN KEY(section_id) REFERENCES sections(id)
);

CREATE INDEX IF NOT EXISTS idx_meetings_section ON meetings(section_id);

CREATE TABLE IF NOT EXISTS instructors (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS section_instructors (
    section_id INTEGER,
    instructor_id INTEGER,
    PRIMARY KEY(section_id, instructor_id),
    FOREIGN KEY(section_id) REFERENCES sections(id),
    FOREIGN KEY(instructor_id) REFERENCES instructors(id)
);

CREATE TABLE IF NOT EXISTS course_embeddings (
    course_id INTEGER PRIMARY KEY,
    embedding BLOB NOT NULL,
    FOREIGN KEY(course_id) REFERENCES courses(id)
);