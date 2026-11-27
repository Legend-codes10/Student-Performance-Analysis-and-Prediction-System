from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import uvicorn

from database import SessionLocal, engine, Base
import models
import schemas
import crud

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Student Performance API",
    description="A RESTful API to manage and analyze student performance data.",
    version="1.0.0",
)

# Allow frontend origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ─── Health ───────────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {"message": "Student Performance API is running 🎓"}


# ─── Students ─────────────────────────────────────────────────────────────────
@app.post("/students/", response_model=schemas.StudentOut, tags=["Students"])
def create_student(student: schemas.StudentCreate, db: Session = Depends(get_db)):
    existing = crud.get_student_by_email(db, student.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_student(db, student)


@app.get("/students/", response_model=List[schemas.StudentOut], tags=["Students"])
def list_students(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_students(db, skip=skip, limit=limit)


@app.get("/students/{student_id}", response_model=schemas.StudentOut, tags=["Students"])
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = crud.get_student(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@app.put("/students/{student_id}", response_model=schemas.StudentOut, tags=["Students"])
def update_student(student_id: int, student: schemas.StudentCreate, db: Session = Depends(get_db)):
    updated = crud.update_student(db, student_id, student)
    if not updated:
        raise HTTPException(status_code=404, detail="Student not found")
    return updated


@app.delete("/students/{student_id}", tags=["Students"])
def delete_student(student_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_student(db, student_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"message": "Student deleted successfully"}


# ─── Grades ───────────────────────────────────────────────────────────────────
@app.post("/grades/", response_model=schemas.GradeOut, tags=["Grades"])
def add_grade(grade: schemas.GradeCreate, db: Session = Depends(get_db)):
    student = crud.get_student(db, grade.student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return crud.create_grade(db, grade)


@app.get("/grades/", response_model=List[schemas.GradeOut], tags=["Grades"])
def list_grades(student_id: Optional[int] = None, db: Session = Depends(get_db)):
    return crud.get_grades(db, student_id=student_id)


@app.get("/grades/{grade_id}", response_model=schemas.GradeOut, tags=["Grades"])
def get_grade(grade_id: int, db: Session = Depends(get_db)):
    grade = crud.get_grade(db, grade_id)
    if not grade:
        raise HTTPException(status_code=404, detail="Grade not found")
    return grade


@app.put("/grades/{grade_id}", response_model=schemas.GradeOut, tags=["Grades"])
def update_grade(grade_id: int, grade: schemas.GradeCreate, db: Session = Depends(get_db)):
    updated = crud.update_grade(db, grade_id, grade)
    if not updated:
        raise HTTPException(status_code=404, detail="Grade not found")
    return updated


@app.delete("/grades/{grade_id}", tags=["Grades"])
def delete_grade(grade_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_grade(db, grade_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Grade not found")
    return {"message": "Grade deleted successfully"}


# ─── Analytics ────────────────────────────────────────────────────────────────
@app.get("/analytics/summary", tags=["Analytics"])
def get_summary(db: Session = Depends(get_db)):
    return crud.get_summary(db)


@app.get("/analytics/top-students", tags=["Analytics"])
def top_students(limit: int = 5, db: Session = Depends(get_db)):
    return crud.get_top_students(db, limit=limit)


@app.get("/analytics/subject-averages", tags=["Analytics"])
def subject_averages(db: Session = Depends(get_db)):
    return crud.get_subject_averages(db)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
