import sqlite3
from sentence_transformers import SentenceTransformer
from collections import defaultdict
import numpy as np
from parse import parse_question

TERM = "SP2027"
ALL_DAYS = "MTWRFSU"
QUEREY_PROMPTS = ["What are the vibes?", "Now tell me what you want what you really really want", "Watchu looking for?", "What are we feeling?", "Classes?"]

embed_model = SentenceTransformer("all-MiniLM-L6-v2", local_files_only=True)

conn = sqlite3.connect(f'course_{TERM}.db')
conn.execute("PRAGMA foreign_keys = ON")
cur = conn.cursor()

rows = cur.execute("""
    SELECT c.id, c.code, c.title, e.embedding
    FROM courses c
    JOIN course_embeddings e ON e.course_id = c.id
""").fetchall()

ids = [row[0] for row in rows]
embed_matrix = np.array([np.frombuffer(row[3], dtype="float32") for row in rows])

def to_seconds(t):
    hours, minutes = t.split(":")
    return int(hours) * 3600 + int(minutes) * 60

def to_clock(seconds): # For testing loop at bottom
    if seconds is None:
        return "TBA"
    return f"{seconds // 3600}:{seconds % 3600 // 60:02d}"

def find_sections(cur, filters):
    conditions, parameters = [], []

    if filters.get("open_only"):
        conditions.append("s.status IN ('O', 'R')")

    campus = filters.get("campus")
    if campus:
        marks = ", ".join("?" for _ in campus)
        conditions.append(f"c.campus IN ({marks})")
        parameters.extend(campus)

    exclude = set(filters.get("exclude_days") or [])
    if filters.get("only_days"):
        exclude |= set(ALL_DAYS) - set(filters["only_days"])
    for day in sorted(exclude):
        conditions.append("""NOT EXISTS (
            SELECT 1 FROM meetings m
            WHERE m.section_id = s.id AND m.weekdays LIKE ?)""")
        parameters.append(f"%{day}%")

    if filters.get("earliest_start"):
        conditions.append("""NOT EXISTS (
            SELECT 1 FROM meetings m
            WHERE m.section_id = s.id AND m.start_time < ?)""")
        parameters.append(to_seconds(filters["earliest_start"]))

    if filters.get("latest_end"):
        conditions.append("""NOT EXISTS (
            SELECT 1 FROM meetings m
            WHERE m.section_id = s.id AND m.end_time > ?)""")
        parameters.append(to_seconds(filters["latest_end"]))

    # Mudd counts a full class as 3 credits
    credits = "(CASE WHEN c.campus = 'HM' THEN c.credits / 3.0 ELSE c.credits END)"
    if filters.get("min_credits") is not None:
        conditions.append(f"{credits} >= ?")
        parameters.append(filters["min_credits"])
    if filters.get("max_credits") is not None:
        conditions.append(f"{credits} <= ?")
        parameters.append(filters["max_credits"])

    where = "WHERE " + " AND ".join(conditions) if conditions else ""
    return cur.execute(f"""
        SELECT s.course_id, s.id
        FROM sections s
        JOIN courses c ON c.id = s.course_id
        {where}
    """, parameters).fetchall()

def section_details(cur, section_id):
    number, status, seats_filled, seats_total, perm_count = cur.execute("""
        SELECT section_number, status, seats_filled, seats_total, perm_count
        FROM sections
        WHERE id = ?
    """, (section_id,)).fetchone()

    instructors = cur.execute("""
        SELECT i.name
        FROM instructors i
        JOIN section_instructors si ON si.instructor_id = i.id
        WHERE si.section_id = ?

    """, (section_id,)).fetchall()
    instructors = [row[0] for row in instructors] # Gets rid of the tuples it comes in

    meetings = cur.execute("""
        SELECT weekdays, locations, start_time, end_time
        FROM meetings
        WHERE section_id = ?
    """, (section_id,)).fetchall()

    meetings = [
        {"weekdays": days, "locations": locations, "start_time": start_time, "end_time": end_time}
        for days, locations, start_time, end_time in meetings
    ]

    return {
        "number": number,
        "status": status,
        "seats_filled": seats_filled,
        "seats_total": seats_total,
        "perm_count": perm_count,
        "meetings": meetings,
        "instructors": instructors
    }

def search_course(filters, limit=10, sections_per_course=3):
    if filters["topic"]:
        querey_vector = embed_model.encode(filters["topic"], normalize_embeddings=True)
        scores = embed_matrix @ querey_vector
    else:
        scores = np.zeros(len(ids))

    by_course = defaultdict(list)
    for course_id, section_id in find_sections(cur, filters):
        by_course[course_id].append(section_id)

    results = []
    shown = 0
    for i in np.argsort(-scores):
        if shown >= limit:
            break
        sections = by_course.get(ids[i])
        if not sections:
            continue

        visible = sections[:min(sections_per_course, limit - shown)]
        results.append({
            "score": float(scores[i]),
            "code": rows[i][1],
            "title": rows[i][2],
            "sections": [section_details(cur, section_id) for section_id in visible],
            "more": len(sections) - len(visible),
        })
        shown += len(visible)
    return results


if __name__ == "__main__":
    while True:
        querey = input(f"{np.random.default_rng().choice(QUEREY_PROMPTS)}: ")
        if not querey:
            break

        results = search_course(parse_question(querey))

        if not results:
            print("No courses found")
        for r in results:
            print(f"{r["score"]:.3f}  {r["code"]}  {r["title"]}")
            for s in r["sections"]:
                print(f"       - Section {s["number"]:02d}  {s["status"]}")
                for m in s["meetings"]:
                    print(f"           {m["weekdays"] or 'TBA'}  {to_clock(m["start_time"])}-{to_clock(m["end_time"])}  {m["locations"]}")
            if r["more"]:
                print(f"         +{r["more"]} more")