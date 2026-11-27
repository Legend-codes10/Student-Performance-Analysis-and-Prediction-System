"""Shared API helpers — thin wrapper around requests to the FastAPI backend."""
import requests

BASE = "http://localhost:8000"


def _get(path, params=None):
    r = requests.get(f"{BASE}{path}", params=params, timeout=8)
    r.raise_for_status()
    return r.json()


def _post(path, data):
    r = requests.post(f"{BASE}{path}", json=data, timeout=8)
    r.raise_for_status()
    return r.json()


def _put(path, data):
    r = requests.put(f"{BASE}{path}", json=data, timeout=8)
    r.raise_for_status()
    return r.json()


def _delete(path):
    r = requests.delete(f"{BASE}{path}", timeout=8)
    r.raise_for_status()
    return r.json()


# ── Students ───────────────────────────────────────────────────────────────────
def get_students():          return _get("/students/")
def get_student(sid):        return _get(f"/students/{sid}")
def create_student(d):       return _post("/students/", d)
def update_student(sid, d):  return _put(f"/students/{sid}", d)
def delete_student(sid):     return _delete(f"/students/{sid}")

# ── Grades ─────────────────────────────────────────────────────────────────────
def get_grades(student_id=None):
    params = {"student_id": student_id} if student_id else None
    return _get("/grades/", params=params)

def create_grade(d):         return _post("/grades/", d)
def update_grade(gid, d):    return _put(f"/grades/{gid}", d)
def delete_grade(gid):       return _delete(f"/grades/{gid}")

# ── Analytics ──────────────────────────────────────────────────────────────────
def get_summary():           return _get("/analytics/summary")
def get_top_students(n=5):   return _get("/analytics/top-students", {"limit": n})
def get_subject_averages():  return _get("/analytics/subject-averages")
