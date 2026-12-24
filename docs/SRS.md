# Software Requirements Specification (SRS)

## Project team

| Member | Registration number |
|---|---|
| Musawir Shaikh | 2412198 |
| Arshan Ali | 2412163 |


**System:** Academic Workload Planner  
**Version:** 1.0 · **Platform:** local Windows/Linux, browser-based Streamlit client and localhost Flask API.  
**Users:** university students, primarily two or more separate accounts.

## 1. Introduction: purpose, scope and audience

Audience: students, developers, testers and course evaluator. FR/NFR identifiers refer to the semester project brief. References: CSC3109 Semester Project and supplied Report Outline.

### Problem and scope
Students manage overlapping assignments and examinations with variable workload. The proposed system records structured academic work, prioritizes remaining tasks, compares requirements with available study time, identifies deadline conflicts, and suggests feasible study allocations. It is not an automatic calendar sync or deployed internet application.

## 2. Overall description

Stakeholders: students (registered users), development team (maintenance), instructor (evaluation). Students need basic browser skills. Local Python, SQLite and two localhost processes are required. See README for user documentation. No cloud, external APIs or ML.

## 3. External interface requirements

User interface: Streamlit forms, navigation and tables. Hardware: ordinary student computer, keyboard and display. Software: Python, Flask, Streamlit, SQLite. Communication: localhost HTTP JSON with Bearer JWT on protected requests.

## 4. System features and acceptance criteria

| ID | Functional requirement | Acceptance criterion |
|---|---|---|
| FR-01 | Course and task CRUD | Authenticated users create/read/update/delete own records; others cannot access. |
| FR-02 | Priority formula: urgency, importance, effort | Scores are deterministic, documented and sorted descending. |
| FR-03 | Workload comparison | Users enter study capacity by date; schedule includes allocated and available hours. |
| FR-04 | Detect conflicts/deadlines | API indicates unschedulable tasks and capacity shortfalls. |
| FR-05 | Constraint-aware scheduling | Allocations stay within daily availability, deadlines, and dependencies. |
| FR-06 | Dependencies | Prevent self/cyclic dependencies and completion before prerequisite completion. |
| FR-07 | Analytics | Total, completed, pending, overdue, completion percentage, and remaining hours. |
| FR-08 | Registration/login | Unique usernames; hashed passwords; invalid login denied. |
| FR-09 | JWT authentication | Signed expiring token with subject/id, issued-at, expiration; invalid/expired denied. |
| FR-10 | Multi-view Streamlit UI | Views for dashboard, courses, tasks, availability, dependencies, priorities/schedule. |
| FR-11 | Logout/expiry handling | UI clears local token on logout or backend 401 and requires reauthentication. |

### Data requirements
- User: unique username, password hash, role.
- Course: name, code, owner; owner-specific unique code.
- Task: course, owner, title, type, ISO deadline, importance 1..5, estimated and completed effort, status.
- Availability: user, ISO date, hours 0..24.
- Dependency: child task ID and prerequisite task ID, no self-links and no graph cycle.

## 5. Non-functional requirements
| ID | Requirement | Verification |
|---|---|---|
| NFR-01 | Usable interface | Forms, clear errors, six navigation areas |
| NFR-02 | Maintainable/modules | Separated DB, auth, planner, Flask, Streamlit files |
| NFR-03 | Modularity | Separate planner functions |
| NFR-04 | Reliability | Validation and SQLite constraints; unit and integration tests |
| NFR-05 | Data integrity | Foreign keys, uniqueness, valid ranges, ownership checks |
| NFR-06 | Portability | Python dependencies, SQLite, browser/localhost |
| NFR-07 | Traceability | STS references all FR IDs |
| NFR-08 | Privacy | JWT verification, user-scoped queries, password hashes |

### Use cases
**UC-01:** Student registers → logs in → receives JWT.  
**UC-02:** Student creates six courses and tasks for each; changes statuses.  
**UC-03:** Student sets daily available hours, attaches prerequisites, generates plan.  
**UC-04:** Student views overdue and remaining workload metrics.  
**UC-05:** Student attempts foreign-user access; receives 404/401.

## 6. Other requirements: limits and assumptions
Daily capacities are explicitly entered; absent dates have zero capacity. Priority formula is an educational heuristic, not ML. Planner schedules up to 90 days via API and can mark tasks unschedulable. Local-only data; no external provider or cloud deployment. Demo accounts intentionally use known passwords and should not be exposed online.

### Quality and business rules
No measured latency target is specified; local responsiveness must be checked during demo. No physical safety-critical functions. Passwords are hashed, JWT expires after 60 minutes, and ownership is enforced by API. Daily capacity is 0–24 hours.

### Appendix A: Glossary
JWT: JSON Web Token; CRUD: create/read/update/delete; CI: continuous integration.
### Appendix B: Analysis models
See SDS architecture, ER and UML models.
### Appendix C: Future enhancements
Optional calendar export and improved scheduling optimization; not required for current scope.
