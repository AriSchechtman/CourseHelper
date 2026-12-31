# CourseHelper
## Quick Caveat
This is a project I am using to help me learn SQL and AI APIs. Because of this, the layout for this project definitely could be improved upon if I was just working heavily with AI. Its starting to actually seem useful now though so I might later add a front end and optimize it more later.
## How it Works
Takes data from a json file of all the courses for a term and moves it into a SQLite database.
*(Is this actually practical to do? Maybe not but I want to practice SQL okay)*

When you make a querey, it is sent to haiku 5.5 to seperate the thinfs that are vibe based and things that can be turned into strict SQL filters.

An embdeding model (Sentence Transformer all-MiniLM-L6-v2) embeds each querey into a vector and uses cosine similarity to find closest matching courses.

SQL filters are then applied to find all the valid course sections

## ER Diagram
This is layed out how it is so no data is stored twice. Is this the best layout? Probably, maybe, I think.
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

## TO-DO
- [x] ADD SQL search filters
- [x] LLM filter to seperate strict SQL filters and vibes from a plain text prompt
- [ ] Eval and Test Set
    - [ ] Check for repeating classes that show up a ton
- [ ] Fine tune embedding model
    - [ ] Maybe look for unused dimensions
    - [ ] Training data from past terms?????
- [ ] Front end web app????? UGHHH (I might just have claude do it :))
- [ ] Make README better so I sound smart :)