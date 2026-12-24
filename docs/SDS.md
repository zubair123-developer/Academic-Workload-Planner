# Software Design Specification (SDS)

## Project team

| Member | Registration number |
|---|---|
| Musawir Shaikh | 2412198 |
| Arshan Ali | 2412163 |


## 1. Purpose and scope
Design of the local multi-user academic planner for implementation and verification.

## 2. General constraints
Hardware: student computer. Software: Python, Flask, Streamlit and SQLite. Interfaces: HTTP JSON and local browser. Data representation: ISO dates, numeric hours, signed JWT. Network: localhost only. Performance: no benchmark claimed; schedule horizon limited to 90 days. Operational constraints: both processes running, secret configured, local database initialized.

## 3. Data design and 4. Program structure

### Architecture

```mermaid
flowchart LR
  UI[Streamlit UI :8501] -->|HTTP JSON + Bearer JWT| API[Flask API :5000]
  API --> AUTH[auth.py - JWT]
  API --> DB[database.py - SQLite]
  API --> PLAN[planner.py - priority/dependency/scheduler/analytics]
  DB --> STORE[(academic.db)]
```

All authorization happens on the backend; only the JWT subject determines ownership.

## 2. Entity relationships

```mermaid
erDiagram
  USERS ||--o{ COURSES : owns
  USERS ||--o{ TASKS : owns
  USERS ||--o{ AVAILABILITY : sets
  COURSES ||--o{ TASKS : contains
  TASKS ||--o{ DEPENDENCIES : dependent_task
  TASKS ||--o{ DEPENDENCIES : prerequisite_task
```

**Tables:**
- `users(id PK, username UQ, password_hash, role)`.
- `courses(id PK, user_id FK, course_name, course_code, UNIQUE(user_id,course_code))`.
- `tasks(id PK, user_id FK, course_id FK, title, task_type, due_date, importance CHECK 1..5, estimated_hours CHECK >0, completed_hours CHECK >=0, status CHECK enum)`; composite ownership FK `(course_id,user_id)` to `courses(id,user_id)`.
- `availability(id PK,user_id FK,study_date,available_hours,UNIQUE(user_id,study_date))`.
- `dependencies(task_id FK,depends_on_id FK, PRIMARY KEY(task_id,depends_on_id))`.

## 3. Priority score algorithm

Let `D` = calendar days until due, `R = max(0,estimated_hours-completed_hours)`, `I` = importance (1..5).

- `U = 1/(D+1)` if `D>=0`, else `U = 1+abs(D)`.
- `E = min(R/8,1)`.
- `P = 50U + 10I + 5E`.

Higher P is scheduled before lower P among eligible tasks. Urgency dominates very near / overdue deadlines, while importance matters for distant deadlines; effort acts as a small tiebreaker.

## 4. Greedy scheduling heuristic

1. Load only user's incomplete tasks, availability rows and dependencies.
2. Check dependency graph is acyclic (DFS with recursion stack).
3. For each day from today up to requested horizon: read capacity; absent day = 0.
4. Select tasks with work remaining, deadline on or after today, and prerequisites finished/scheduled.
5. Rank eligible tasks by priority for that day, due date and task ID; allocate min(capacity,remaining work).
6. Mark tasks eligible to unlock downstream tasks when their remaining hours become zero.
7. Return dated allocations, total scheduled vs available capacity, unschedulable tasks and deadline-capacity conflict analysis.

**Important limitation:** This is a greedy educational planning heuristic. It may fail to find an optimal schedule even when a feasible allocation exists. Dependencies are considered satisfied during *planning* when fully scheduled, but students must mark them completed in the database before the dependent task can be marked completed in CRUD. It plans in two-decimal-hour increments. Existing completed hours represent effort already spent and do not consume future capacity. Dates earlier than the planning start cannot receive allocations.

## 5. Backend API and validation
Flask uses JSON input validation and parameterized SQL (never string-concatenated user parameters). `@login_required` decodes signed JWT (HS256), validates iat/exp and verifies the subject exists. Database connections enable SQLite foreign keys. Course/task queries filter `user_id`.

## 6. Incremental development iterations
1. Health endpoint, SQLite users table, registration/login/JWT.
2. Authenticated course CRUD.
3. Authenticated task CRUD, relational integrity.
4. Availability, dependencies, priorities, scheduling, analytics.
5. Streamlit UI, integration tests, documentation and CI.

## 7. Failure handling
400 invalid payload; 401 missing/invalid/expired authentication; 404 nonexistent or foreign-owned resource; 409 duplicates/dependency conflicts; normal success 200 or 201. Unscheduled tasks are reported rather than silently dropped.

## 5. Major components
Frontend: forms, navigation and result display. Backend: request validation, authentication, ownership and planner orchestration. Storage: SQLite schema, foreign keys and parameterized queries. Daily workload groups remaining effort by deadline; weekly workload groups seven consecutive days. These are demand indicators, not scheduled allocations.

## 6. UML diagrams
### Use-case model
```mermaid
flowchart LR
 Student((Student)) --> Register[Register / login]
 Student --> CRUD[Manage courses and tasks]
 Student --> Capacity[Set availability]
 Student --> Dependencies[Manage prerequisites]
 Student --> Plan[Generate plan and view analytics]
 Student --> Logout[Logout]
```
### Logical class model (design entities, not Python classes)
```mermaid
classDiagram
 User "1" --> "*" Course
 User "1" --> "*" Task
 User "1" --> "*" Availability
 Course "1" --> "*" Task
 Task "1" --> "*" Dependency
 class User {
  int id
  string username
  string password_hash
 }
 class Task {
  int id
  string title
  date due_date
  float estimated_hours
  string status
 }
```
### Authentication sequence
```mermaid
sequenceDiagram
 actor Student
 participant UI as Streamlit
 participant API as Flask
 participant DB as SQLite
 Student->>UI: Enter credentials
 UI->>API: POST /api/login
 API->>DB: Read user and hash
 DB-->>API: User record
 API-->>UI: Signed JWT or 401
 UI->>API: GET /api/tasks + Bearer JWT
 API->>API: Verify signature, expiry and subject
 API->>DB: Query tasks by authenticated user ID
 DB-->>API: Owned records
 API-->>UI: JSON records
```
