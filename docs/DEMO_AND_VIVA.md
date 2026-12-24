# 5-minute demonstration and viva preparation

## Project team

| Member | Registration number |
|---|---|
| Musawir Shaikh | 2412198 |
| Arshan Ali | 2412163 |


## Demo sequence
- **0:00–0:40:** Show folder structure and `README.md`. Explain client/server split: Streamlit on 8501, Flask on 5000, SQLite on disk.
- **0:40–1:15:** Run `/api/health`, register/login demo account and explain signed, expiring JWT.
- **1:15–2:10:** Navigate Courses and Tasks. Create a sample task, edit status, delete it. Show the due date, importance and effort fields.
- **2:10–2:55:** Set Study Availability and dependencies; demonstrate an invalid cyclic dependency and blocked completion.
- **2:55–3:45:** Show priority ranks, generated schedule, insufficient-capacity warning and analytics.
- **3:45–4:25:** Switch Alice → Bob to show isolated records. Explain backend `WHERE user_id=?`.
- **4:25–5:00:** Show `pytest` and `.github/workflows/tests.yml`, and explain iterative/incremental development.

## Code locations you should know
- `backend/app.py`: route decorators, HTTP verbs, validation, ownership checks.
- `backend/auth.py`: JWT issue, verify, expiration, `@login_required`.
- `backend/database.py`: SQLite connection, constraints, relational schema.
- `backend/planner.py`: `priority_score`, `detect_cycle`, `build_schedule`, `analytics`.
- `frontend/streamlit_app.py`: interface, form submission and REST requests.
- `tests/`: pure unit and Flask integration tests; isolation from live data.

## Viva quick answers
**Why Flask?** Small REST server, easy to expose JSON endpoints, separate UI and business logic.  
**Why Streamlit?** Required local interactive multi-view UI that calls HTTP API.  
**Why SQLite?** Local relational DB with foreign keys and constraints; no server setup.  
**Why JWT?** Signed token conveys identity across API calls; backend validates signature and expiry, not merely presence.  
**Password safety?** `generate_password_hash` stores salted hashes; password never stored in plaintext.  
**Why parameterized SQL?** Bind values separately to reduce SQL injection risk.  
**Why foreign keys?** Enforce referential integrity across user → course → task.  
**Why use `user_id` in every course/task query?** Enforce multi-user isolation in the backend.  
**Why not trust UI restrictions?** An attacker can call the REST API directly.  
**What is CRUD?** Create/Read/Update/Delete via POST/GET/PUT/DELETE.  
**Why priority formula?** Simple explainable score combining time pressure, importance and remaining work.  
**Why greedy scheduler?** Deterministic, explainable, modular heuristic; not mathematically optimal.  
**What is dependency cycle?** A chain where a task indirectly depends on itself; DFS rejects it.  
**What is CI?** Automated tests on GitHub pushes/PRs. **CD?** Automated deployment; intentionally not included because project runs locally.  
**Which lifecycle model?** Iterative/incremental: auth → courses → tasks → algorithms → UI/tests.  
**What is input vs output of `build_schedule`?** Input: task dictionaries, per-day capacity, edges and start/horizon; output: dated allocations, remaining unschedulable work and capacity conflicts.  
**What is modularity?** Each module has a clear responsibility, allowing independent testing and maintenance.

## Submission checklist
- [ ] Run `python -m pytest -q` on your Windows machine.
- [ ] Demonstrate two separate accounts with 6 courses × 9 tasks each.
- [ ] Take screenshots of Login, Dashboard, Courses, Tasks, Dependencies, Schedule, pytest.
- [ ] Review SRS, SDS and STS against Sir's specific instructions.
- [x] Team details added as supplied.
- [ ] Make presentation/demo recording if assigned separately.
- [ ] Never include `.env`, local database with personal records, or `.venv` in a public repository.
