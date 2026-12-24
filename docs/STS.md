# Software Test Specification (STS)

## Project team

| Member | Registration number |
|---|---|
| Musawir Shaikh | 2412198 |
| Arshan Ali | 2412163 |


## 1. Testing goals
Verify API correctness, data isolation, relational constraints, planner decisions, usability flow and repeatability.

## 2. Automated tests and traceability

| Test ID | Requirement(s) | Test | Expected result |
|---|---|---|---|
| UT-01 | FR-02 | Earlier deadline, same importance | Higher priority |
| UT-02 | FR-06 | Cycle and acyclic prerequisite graphs | Cycle detected accurately |
| UT-03 | FR-05,FR-06 | Dependent task higher importance than prerequisite | Prerequisite scheduled first |
| UT-04 | FR-03,FR-04,FR-05 | 5h task vs 2h capacity | 2h allocated and 3h unschedulable |
| UT-05 | FR-07 | One done, one pending | 50% complete, remaining calculated |
| IT-01 | FR-08,FR-09,FR-11 | Register, login, profile, missing token | Valid JWT works; anonymous denied |
| IT-02 | FR-01,NFR-08 | Two users, own/foreign courses/tasks, CRUD | Foreign access denied |
| IT-03 | FR-05,FR-06 | Add prereq, attempt cycle, complete blocked task | Reject cycle and invalid completion |
| IT-04 | FR-03,FR-05 | Save capacity; call schedule | JSON schedule returned |
| UI-01 | FR-10 | Manual browser navigation and forms | All six views usable |

Automated files: `tests/test_planner.py`, `tests/test_api.py`. Run `python -m pytest -q` after `pip install -r requirements.txt`. API tests use temporary SQLite files, never the demo database.

## 3. Manual validation steps
1. Launch Flask and Streamlit; verify API `/api/health`.
2. Login as `demo_alice`; view six courses and 8–12 tasks per course.
3. Create/update/delete a course and task; observe list changes.
4. Save tomorrow's capacity, add dependency and generate schedule.
5. Confirm analytics and priority list.
6. Logout; confirm dashboard unavailable.
7. Login as `demo_bob`; confirm Alice's records are not shown.
8. Try using Bob's token to access Alice's task ID via GET; expect HTTP 404.
9. Temporarily remove `Authorization` from protected route; expect HTTP 401.
10. Mark dependent task complete before prerequisite; expect HTTP 409.

## 4. Scope and test environment
Recommended: Python 3.11–3.13, local SQLite, Flask 3.x, Streamlit 1.x, Windows PowerShell and GitHub Actions Ubuntu 3.12. No deployed services required. Results depend on installed packages; unexecuted tests should never be reported as passed.

## 5. Introduction and scope
Audience: developers, tester and instructor. Test identifiers UT, IT and UI denote unit, integration and manual UI tests. In scope: local workflows, security and planning; out of scope: cloud, mobile and external integrations.
## 6. Test strategy and environment
Unit tests exercise pure planner functions; integration tests use Flask test client and temporary SQLite; system tests use local Streamlit and Flask. Hardware: student PC. Software: Python, pytest, Flask, PyJWT, Streamlit. Test-only JWT secret is configured in CI.
## 7. Schedule, control and resources
Run unit tests first, then integration, then manual UI, then GitHub CI. Developers fix defects and rerun affected tests. Evaluator reviews evidence. Resources: student PC, Python dependencies, isolated database, GitHub repository.
## 8. Additional detailed test cases
| ID | Requirement | Input/action | Expected | Actual |
|---|---|---|---|---|
| UT-07 | FR-02 | Importance 0 or 6 | ValueError | Passed |
| UT-08 | FR-02 | Negative effort | ValueError | Passed |
| UT-09 | FR-03 | 5h due, 2h capacity | Daily and weekly overload | Passed |
| UT-10 | FR-03 | Empty tasks, zero capacity | Zero utilization | Passed |
| IT-05 | FR-08/09 | Wrong password, duplicate account, malformed/expired/forged JWT | 401 or 409 | Not executed |
## 9. Status reporting
11 planner tests passed locally (see evidence/local_unit_tests.txt). API tests and UI not verified because dependencies are unavailable in review environment. Original suite: six unit tests passed; three integration setup errors due to missing Flask. No successful GitHub CI run verified.
## 10. Major deliverables
Test source, local unit log, CI workflow, manual steps and this specification.
## 11. Risks and assumptions
Missing dependencies, incorrect local secret, stale demo data and greedy scheduling limitations. Clean environment and fresh seed assumed.
## 12. Exit criteria
All unit and integration tests pass, manual UI workflows verified, no unresolved data-isolation defects, successful GitHub Actions evidence attached. Exit criteria not yet met.
