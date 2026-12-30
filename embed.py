from sentence_transformers import SentenceTransformer
import sqlite3
from pathlib import Path
import numpy as np

TERM = "SP2027"

conn = sqlite3.connect(f'course_{TERM}.db')
conn.execute("PRAGMA foreign_keys = ON")
conn.executescript(Path("schema.sql").read_text())
cur = conn.cursor()

rows = cur.execute("SELECT id, title, description FROM courses").fetchall()
ids = [row[0] for row in rows]
texts = [f"{title}. {description}" if description else title for _, title, description in rows]

model = SentenceTransformer("all-MiniLM-L6-v2")

A = model.encode(texts, normalize_embeddings=True, show_progress_bar=True)

for id, vector in zip(ids, A):
    vector = vector.astype("float32").tobytes()
    cur.execute("INSERT INTO course_embeddings VALUES (?, ?)", (id, vector))

conn.commit()
conn.close()