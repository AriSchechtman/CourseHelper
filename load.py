import json, sqlite3
from pathlib import Path

TERM = "SP2027"

with open(f'data/data_{TERM}.json', 'r', encoding='utf-8') as f:
    sections = json.load(f)


conn = sqlite3.connect(f'course_{TERM}.db')
conn.execute("PRAGMA foreign_keys = ON")
conn.executescript(Path("schema.sql").read_text())
cur = conn.cursor()


for section in sections:
    try:
        # Course Info
        department = section["course"]["code"]["department"]
        course_number = section["course"]["code"]["courseNumber"]
        suffix = section["course"]["code"]["suffix"]
        campus = section["course"]["code"]["affiliation"]
        code = f"{department} {course_number:03d}{suffix} {campus}"

        cur.execute(
            """
            INSERT INTO courses
                (code, department, course_number, suffix, campus, title, credits, description)
            VALUES
                (:code, :department, :course_number, :suffix, :campus, :title, :credits, :description)
            ON CONFLICT(code) DO NOTHING
            """,
            {
                "code": code,
                "department": department,
                "course_number": course_number,
                "suffix": suffix,
                "campus": campus,
                "title": section["course"]["title"],
                "credits": section["credits"],
                "description": section["course"]["description"]
            },
        )

        cur.execute("SELECT id FROM courses WHERE code = ?", (code,))
        course_id = cur.fetchone()[0]

        for area in section["courseAreas"]:
            cur.execute(
                """
                INSERT INTO course_areas
                    (course_id, area)
                VALUES
                    (?, ?)
                ON CONFLICT(course_id, area) DO NOTHING
                """,
                (
                    course_id,
                    area
                ),
            )
        
        cur.execute(
            """
            INSERT INTO sections
                (course_id, section_number, status, perm_count, seats_filled, seats_total)
            VALUES
                (:course_id, :section_number, :status, :perm_count, :seats_filled, :seats_total)
            """,
            {
                "course_id": course_id,
                "section_number": section["identifier"]["sectionNumber"],
                "status": section["status"],
                "perm_count": section["permCount"],
                "seats_filled": section["seatsFilled"],
                "seats_total": section["seatsTotal"]
            },
        )

        section_id = cur.lastrowid

        for meeting in section["schedules"]:
            start_time = None if meeting["startTime"] == 0 else meeting["startTime"]
            end_time = None if meeting["endTime"] == 0 else meeting["endTime"]
            cur.execute(
                """
                INSERT INTO meetings
                    (section_id, weekdays, locations, start_time, end_time)
                VALUES
                    (:section_id, :weekdays, :locations, :start_time, :end_time)
                """,
                {
                    "section_id": section_id,
                    "weekdays": ''.join(meeting["days"]),
                    "locations": '; '.join(meeting["locations"]),
                    "start_time": start_time,
                    "end_time": end_time
                },
            )

        for instructor in section["instructors"]:
            cur.execute(
                """
                INSERT INTO instructors
                    (name)
                VALUES
                    (?)
                ON CONFLICT(name) DO NOTHING
                """,
                (
                    (instructor["name"],)
                ),
            )

            cur.execute("SELECT id FROM instructors WHERE name = ?", (instructor["name"],))
            instructor_id = cur.fetchone()[0]

            cur.execute(
                """
                INSERT INTO section_instructors
                    (section_id, instructor_id)
                VALUES
                    (?, ?)
                """,
                (
                    section_id,
                    instructor_id
                ),
            )
    except Exception:
        print(section)
        raise

conn.commit()
conn.close()