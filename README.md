# Student Performance Analysis and Prediction System

A full-stack Student Performance management and analytics application built with **FastAPI**, **SQLite / SQLAlchemy**, **Streamlit**, and **React (Vite + Recharts)**.

## Project Structure

```
Student_Performance/
├── backend/            # FastAPI REST API + SQLAlchemy ORM + SQLite
│   ├── main.py         # API endpoints (Students, Grades, Analytics)
│   ├── database.py     # SQLite database connection
│   ├── models.py       # SQLAlchemy models (Student, Grade)
│   ├── schemas.py      # Pydantic schemas
│   ├── crud.py         # Database CRUD & analytics queries
│   ├── seed.py         # Demo data seeder
│   └── requirements.txt
├── streamlit_app/      # Streamlit interactive dashboard frontend
│   ├── app.py
│   ├── api.py
│   ├── requirements.txt
│   └── pages_app/
├── frontend/           # React + Vite frontend
├── start_backend.bat
├── start_frontend.bat
├── start_streamlit.bat
└── seed_data.bat
```

## Quick Start

### 1. Start the Backend (FastAPI)
```bat
start_backend.bat
```
- API runs at `http://localhost:8000`
- Interactive Swagger docs at `http://localhost:8000/docs`

### 2. Seed Demo Data (Optional)
```bat
seed_data.bat
```

### 3. Start the Frontend

**Option A: Streamlit**
```bat
start_streamlit.bat
```
- Runs at `http://localhost:8501`

**Option B: React + Vite**
```bat
start_frontend.bat
```
- Runs at `http://localhost:5173`
