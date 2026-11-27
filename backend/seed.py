"""
seed.py – Populate the database with sample data for testing.
Run: python seed.py  (from the backend/ directory with venv activated)
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal, engine, Base
import models
import crud
import schemas

Base.metadata.create_all(bind=engine)
db = SessionLocal()

STUDENTS = [
    {"name": "Alice Johnson",   "email": "alice@example.com",   "age": 20, "gender": "Female", "course": "Computer Science"},
    {"name": "Bob Smith",       "email": "bob@example.com",     "age": 22, "gender": "Male",   "course": "Mathematics"},
    {"name": "Clara Davis",     "email": "clara@example.com",   "age": 21, "gender": "Female", "course": "Physics"},
    {"name": "David Lee",       "email": "david@example.com",   "age": 23, "gender": "Male",   "course": "Computer Science"},
    {"name": "Eva Martinez",    "email": "eva@example.com",     "age": 19, "gender": "Female", "course": "Chemistry"},
    {"name": "Frank Wilson",    "email": "frank@example.com",   "age": 24, "gender": "Male",   "course": "Biology"},
    {"name": "Grace Kim",       "email": "grace@example.com",   "age": 20, "gender": "Female", "course": "Mathematics"},
    {"name": "Henry Brown",     "email": "henry@example.com",   "age": 22, "gender": "Male",   "course": "Physics"},
]

GRADES_TEMPLATE = [
    {"subject": "Mathematics",         "score": 88,  "semester": "Semester 1"},
    {"subject": "Data Structures",     "score": 92,  "semester": "Semester 1"},
    {"subject": "English",             "score": 76,  "semester": "Semester 2"},
    {"subject": "Physics",             "score": 65,  "semester": "Semester 2"},
    {"subject": "Machine Learning",    "score": 95,  "semester": "Semester 3"},
    {"subject": "Database Systems",    "score": 55,  "semester": "Semester 3"},
]

import random

print("Seeding database…")
for idx, s_data in enumerate(STUDENTS):
    existing = crud.get_student_by_email(db, s_data["email"])
    if existing:
        print(f"  Skipping {s_data['name']} (already exists)")
        continue
    student = crud.create_student(db, schemas.StudentCreate(**s_data))
    # Give each student a slightly randomized grade set
    for g_tmpl in GRADES_TEMPLATE:
        variance = random.randint(-15, 10)
        score = max(0, min(100, g_tmpl["score"] + variance))
        crud.create_grade(db, schemas.GradeCreate(
            student_id=student.id,
            subject=g_tmpl["subject"],
            score=score,
            semester=g_tmpl["semester"],
        ))
    print(f"  Added {student.name} with {len(GRADES_TEMPLATE)} grades")

db.close()
print("Done! ✅")
