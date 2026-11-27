from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
import models
import schemas


def _score_to_letter(score: float) -> str:
    if score >= 90:
        return "A+"
    elif score >= 80:
        return "A"
    elif score >= 70:
        return "B"
    elif score >= 60:
        return "C"
    elif score >= 50:
        return "D"
    else:
        return "F"


# ─── Students ──────────────────────────────────────────────────────────────────
def get_student(db: Session, student_id: int):
    return db.query(models.Student).filter(models.Student.id == student_id).first()


def get_student_by_email(db: Session, email: str):
    return db.query(models.Student).filter(models.Student.email == email).first()


def get_students(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Student).offset(skip).limit(limit).all()


def create_student(db: Session, student: schemas.StudentCreate):
    db_student = models.Student(**student.model_dump())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


def update_student(db: Session, student_id: int, student: schemas.StudentCreate):
    db_student = get_student(db, student_id)
    if not db_student:
        return None
    for key, value in student.model_dump().items():
        setattr(db_student, key, value)
    db.commit()
    db.refresh(db_student)
    return db_student


def delete_student(db: Session, student_id: int):
    db_student = get_student(db, student_id)
    if not db_student:
        return None
    db.delete(db_student)
    db.commit()
    return db_student


# ─── Grades ────────────────────────────────────────────────────────────────────
def get_grade(db: Session, grade_id: int):
    return db.query(models.Grade).filter(models.Grade.id == grade_id).first()


def get_grades(db: Session, student_id: Optional[int] = None):
    q = db.query(models.Grade)
    if student_id is not None:
        q = q.filter(models.Grade.student_id == student_id)
    return q.all()


def create_grade(db: Session, grade: schemas.GradeCreate):
    data = grade.model_dump()
    data["grade_letter"] = _score_to_letter(data["score"])
    db_grade = models.Grade(**data)
    db.add(db_grade)
    db.commit()
    db.refresh(db_grade)
    return db_grade


def update_grade(db: Session, grade_id: int, grade: schemas.GradeCreate):
    db_grade = get_grade(db, grade_id)
    if not db_grade:
        return None
    data = grade.model_dump()
    data["grade_letter"] = _score_to_letter(data["score"])
    for key, value in data.items():
        setattr(db_grade, key, value)
    db.commit()
    db.refresh(db_grade)
    return db_grade


def delete_grade(db: Session, grade_id: int):
    db_grade = get_grade(db, grade_id)
    if not db_grade:
        return None
    db.delete(db_grade)
    db.commit()
    return db_grade


# ─── Analytics ─────────────────────────────────────────────────────────────────
def get_summary(db: Session):
    total_students = db.query(func.count(models.Student.id)).scalar()
    total_grades = db.query(func.count(models.Grade.id)).scalar()
    avg_score = db.query(func.avg(models.Grade.score)).scalar()
    passing = db.query(func.count(models.Grade.id)).filter(models.Grade.score >= 50).scalar()
    failing = db.query(func.count(models.Grade.id)).filter(models.Grade.score < 50).scalar()
    return {
        "total_students": total_students or 0,
        "total_grades": total_grades or 0,
        "average_score": round(avg_score, 2) if avg_score else 0,
        "passing_grades": passing or 0,
        "failing_grades": failing or 0,
    }


def get_top_students(db: Session, limit: int = 5):
    results = (
        db.query(
            models.Student.id,
            models.Student.name,
            models.Student.course,
            func.avg(models.Grade.score).label("average_score"),
            func.count(models.Grade.id).label("total_grades"),
        )
        .join(models.Grade, models.Student.id == models.Grade.student_id)
        .group_by(models.Student.id)
        .order_by(func.avg(models.Grade.score).desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": r.id,
            "name": r.name,
            "course": r.course,
            "average_score": round(r.average_score, 2),
            "total_grades": r.total_grades,
        }
        for r in results
    ]


def get_subject_averages(db: Session):
    results = (
        db.query(
            models.Grade.subject,
            func.avg(models.Grade.score).label("average"),
            func.count(models.Grade.id).label("count"),
        )
        .group_by(models.Grade.subject)
        .all()
    )
    return [
        {"subject": r.subject, "average": round(r.average, 2), "count": r.count}
        for r in results
    ]
