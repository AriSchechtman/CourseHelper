# CourseHelper

Takes data from a json file of all the courses for a term and moves it into a SQLite database.
*(Is this actually practical to do? Maybe not but I want to practice SQL okay)*
## ER Diagram
```mermaid
erDiagram
    courses ||--o{ sections : ""
    courses ||--o{ course_areas : ""
    courses ||--|| course_embeddings : ""
    sections ||--o{ meetings : ""
    sections ||--o{ section_instructors : ""
    instructors ||--o{ section_instructors : ""

    courses {
        INTEGER id PK
        TEXT code UK
        TEXT title
        REAL credits
        TEXT description
    }
    course_areas {
        INTEGER course_id PK, FK
        TEXT area
    }
    sections {
        INTEGER id PK
        INTEGER course_id FK
        INTEGER section_number
        TEXT status
    }
    instructors {
        INTEGER id PK
        TEXT name UK
    }
    section_instructors {
        INTEGER section_id PK, FK
        INTEGER instructor_id PK, FK
    }
    meetings {
        INTEGER id PK
        INTEGER section_id FK
        TEXT weekdays
        TEXT locations
        INTEGER start_time
        INTEGER end_time
    }
    course_embeddings {
        INTEGER course_id PK, FK
        BLOB embedding
    }
```

When you make a querey, an embdeding model (Sentence Transformer all-MiniLM-L6-v2) embeds each querey into a vector and uses cosine similarity to find closest matching courses

## TO-DO
- [ ] ADD SQL search filters
- [ ] LLM filter to seperate strict SQL filters and vibes from a plain text prompt
- [ ] Eval and Test Set
- [ ] Make README better so I sound smart :)