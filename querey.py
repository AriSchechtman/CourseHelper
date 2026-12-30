import sqlite3
from sentence_transformers import SentenceTransformer
from pathlib import Path
import numpy as np
import os

TERM = "SP2027"

model = SentenceTransformer("all-MiniLM-L6-v2", local_files_only=True)


conn = sqlite3.connect(f'course_{TERM}.db')
conn.execute("PRAGMA foreign_keys = ON")
conn.executescript(Path("schema.sql").read_text())
cur = conn.cursor()

rows = cur.execute("""
    SELECT c.id, c.code, c.title, e.embedding
    FROM courses c
    JOIN course_embeddings e ON e.course_id = c.id
""").fetchall()

ids = [row[0] for row in rows]
embed_matrix = np.array([np.frombuffer(row[3], dtype="float32") for row in rows])

while True:
    os.system("clear")
    querey = input("Give me the vibes:\n")

    querey_vector = model.encode(querey, normalize_embeddings=True)
    scores = embed_matrix @ querey_vector

    for i in np.argsort(-scores)[:10]:

        print(f"{scores[i]:.3f}  {rows[i][1]} {rows[i][2]}")

    input()


