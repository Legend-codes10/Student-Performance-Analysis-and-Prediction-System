from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# ─── Grade Schemas ─────────────────────────────────────────────────────────────
class GradeCreate(BaseModel):
    student_id: int
    subject: str = Field(..., min_length=1, max_length=100)
    score: float = Field(..., ge=0, le=100)
    semester: str = Field(..., min_length=1, max_length=20)

    class Config:
        from_attributes = True


class GradeOut(GradeCreate):
    id: int
    grade_letter: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ─── Student Schemas ───────────────────────────────────────────────────────────
class StudentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    age: int = Field(..., ge=5, le=100)
    gender: str = Field(..., min_length=1, max_length=20)
    course: str = Field(..., min_length=1, max_length=100)

    class Config:
        from_attributes = True


class StudentOut(StudentCreate):
    id: int
    created_at: Optional[datetime] = None
    grades: List[GradeOut] = []

    class Config:
        from_attributes = True
