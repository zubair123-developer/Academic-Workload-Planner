# Academic Workload Planner — Software Engineering Semester Project

## Project team

| Member | Registration number |
|---|---|
| Musawir Shaikh | 2412198 |
| Arshan Ali | 2412163 |


A local, multi-user Academic Workload Planner built with **Flask REST API**, **SQLite**, **signed JWT**, and **Streamlit**. Supports course/task CRUD, priority scoring (urgency, importance, effort), study availability, task prerequisites, scheduling under daily capacity and deadlines, conflict reports, and analytics. No external AI or cloud deployment.

## Quick start (Windows PowerShell)

Open the extracted `Academic_Workload_Planner_Complete` folder in VS Code. Open 3 terminals there.

**First time:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

Replace `REPLACE_WITH_A_RANDOM_64_CHARACTER_HEX_STRING` in `.env` with the random value printed. Never share your `.env` or commit it to GitHub.

**Terminal 1 — Flask backend:**

```powershell
.\.venv\Scripts\Activate.ps1
python backend/database.py
python backend/app.py
```

Backend health check: http://127.0.0.1:5000/api/health

**Terminal 2 — Streamlit frontend:**

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run frontend/streamlit_app.py
```

Frontend: http://localhost:8501

**Terminal 3 — Optional demo dataset & tests:**

```powershell
.\.venv\Scripts\Activate.ps1
python seed_demo.py
python -m pytest -q
```

Demo login: **demo_alice / Demo@12345** or **demo_bob / Demo@12345**. `seed_demo.py` adds (without deleting previous records) 2 students, 6 courses each, 8–12 tasks per course. Change the demo passwords for non-demo use.

If PowerShell prevents venv activation, you can use `.\.venv\Scripts\python.exe` to run Python and `.\.venv\Scripts\streamlit.exe` to run Streamlit without activation. If port 5000 is busy, close the older Flask terminal.

## Important: your previous project data

This package comes with **source files only**, not your old `academic.db`. To retain your existing users/courses/tasks, make a backup and copy **your old `backend/academic.db`** into this new project's `backend` directory **before starting it**. Older tables created at early stages may lack new columns and composite relationships; this project does not automatically migrate those schemas. For the simplest clean demo, start with no database and run `seed_demo.py`. Do not overwrite an important database without backup.

## Directory layout

```text
Academic_Workload_Planner_Complete/
  backend/
    app.py         REST endpoints and validation
    auth.py        JWT verification decorator
    database.py    SQLite schema, foreign key rules
    planner.py     Pure priority, graph, scheduler and analytics logic
  frontend/streamlit_app.py  Multi-page user interface
  tests/test_planner.py     Unit tests
  tests/test_api.py         API integration and authorization tests
  docs/SRS.md             Software Requirements Specification
  docs/SDS.md             Software Design Specification
  docs/STS.md             Software Test Specification
  docs/DEMO_AND_VIVA.md   Demo walkthrough and viva notes
  .github/workflows/tests.yml   CI workflow
  seed_demo.py
  requirements.txt
  .env.example
  README.md
```

## API reference

All endpoints except registration, login and health require `Authorization: Bearer <JWT>`.

| Method | Route | Description |
|---|---|---|
| GET | `/api/health` | Health |
| POST | `/api/register` | New student |
| POST | `/api/login` | Password login and JWT |
| GET | `/api/profile` | Current user |
| GET,POST | `/api/courses` | List/create courses |
| PUT,DELETE | `/api/courses/{id}` | Edit/delete owned course |
| GET,POST | `/api/tasks` | List/create tasks |
| GET,PUT,DELETE | `/api/tasks/{id}` | Read/edit/delete owned task |
| GET,POST,DELETE | `/api/tasks/{id}/dependencies` | List/add/remove prerequisite (`depends_on_id`) |
| GET,POST | `/api/availability` | List/upsert daily hours (`study_date`, `available_hours`) |
| GET | `/api/priorities` | Task priority rankings |
| GET | `/api/analytics` | Completion, overdue, pending, hours left |
| GET | `/api/schedule?days=30` | Daily allocation and conflict/unschedulable report |

POST task JSON example:

```json
{"course_id": 1, "title": "Finish OS report", "task_type": "Project", "due_date": "2026-12-24", "importance": 5, "estimated_hours": 5}
```

## Planning rule

`score = 50 × urgency + 10 × importance + 5 × effort`, where urgency is `1/(days_to_due+1)` before a deadline and `1+overdue_days` after; effort is `min(remaining_hours/8,1)`. Greedy scheduler ranks eligible tasks by score daily and allocates within capacity, never after deadline; prerequisites must finish before dependent tasks begin. It reports unschedulable work; it does **not** promise a globally optimal schedule. `docs/SDS.md` describes assumptions and limitations.

## CI

`.github/workflows/tests.yml` runs `python -m pytest -q` on GitHub Actions push and pull request; no deployment/CD pipeline.

## Security boundaries

App is a localhost educational prototype. Passwords are hashed. Backend verifies JWT and ownership; the frontend is not trusted for authorization. `debug=False` is for local development only. Keep `.env`, `.db`, and demo passwords out of public production use.
