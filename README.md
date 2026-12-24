# Academic Workload Planner

## Software Engineering Semester Project

**University:** SZABIST University Larkana  
**Department:** Computer Science  
**Course:** CSC3109 – Introduction to Software Engineering  
**Instructor:** Abdul Muqtadar  
**Section:** BSCS-5B

## Project Team

| Member | Registration Number |
|---|---|
| Zubair Karim | 2412198 |
| Musawir Shaikh | 2412104 |
| Arshan Ali | 2412163 |

## 1. Project Overview

The Academic Workload Planner is a local, multi-user software application designed to help students manage academic tasks, prioritize assignments, identify workload conflicts and generate study schedules based on deadlines and available study hours.

The application is developed using Flask REST API, SQLite, JWT authentication and Streamlit. It follows a modular architecture that separates presentation, business logic, authentication and database operations.

## 2. Project Objectives

- Manage academic courses and tasks efficiently.
- Calculate task priorities using urgency, importance and estimated effort.
- Analyze daily and weekly academic workload.
- Detect deadline conflicts and overloaded study periods.
- Generate study schedules within available study hours.
- Manage task dependencies and prerequisites.
- Provide progress analytics.
- Ensure secure authentication and user-data isolation.
- Implement automated testing and Continuous Integration using GitHub Actions.

## 3. Functional Requirements

| ID | Feature |
|---|---|
| FR-01 | Course and task management (CRUD) |
| FR-02 | Smart priority management |
| FR-03 | Daily and weekly workload analysis |
| FR-04 | Deadline and conflict detection |
| FR-05 | Study schedule generation |
| FR-06 | Task dependency management |
| FR-07 | Progress analytics |
| FR-08 | Account registration and login |
| FR-09 | JWT authentication |
| FR-10 | Multiple Streamlit dashboards |
| FR-11 | Logout and session handling |

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Flask | REST API and backend services |
| Streamlit | Frontend and user dashboards |
| SQLite | Local relational database |
| JWT | Authentication and authorization |
| Pytest | Unit and integration testing |
| Git | Version control |
| GitHub | Source code repository |
| GitHub Actions | Continuous Integration |
| VS Code | Development environment |

## 5. System Architecture

The application follows a layered software architecture:

**Presentation Layer:** Streamlit dashboards provide the user interface for authentication, course management, task management, scheduling and analytics.

**Application Layer:** Flask REST API handles requests, input validation and application workflows.

**Business Logic Layer:** Planning modules calculate task priorities, validate dependencies, analyze workload and generate schedules.

**Authentication Layer:** Signed JWT tokens and ownership checks protect user-specific data and operations.

**Data Access Layer:** SQLite stores users, courses, tasks, dependencies and study availability.

System flow:

User → Streamlit Frontend → Flask REST API → Authentication and Business Logic → SQLite Database

## 6. Project Directory Structure

```text
Academic_Workload_Planner_Complete/
│
├── .github/
│   └── workflows/
│       └── tests.yml
├── backend/
│   ├── __init__.py
│   ├── app.py
│   ├── auth.py
│   ├── database.py
│   └── planner.py
├── frontend/
│   └── streamlit_app.py
├── docs/
│   ├── SRS.md
│   ├── SDS.md
│   ├── STS.md
│   └── DEMO_AND_VIVA.md
├── tests/
│   ├── test_api.py
│   └── test_planner.py
├── evidence/
│   ├── Local_Test_Results.jpg
│   ├── GitHub_CI_Success.png
│   ├── GitHub_CI_Test_Results.png
│   └── local_unit_tests.txt
├── .env.example
├── .gitignore
├── requirements.txt
├── seed_demo.py
├── start_backend.bat
├── start_frontend.bat
├── SUBMISSION_CHECKLIST.md
└── README.md
```

## 7. Installation and Execution

### Prerequisites

- Python 3
- Python pip
- Git
- VS Code or another suitable code editor

### Step 1: Clone the Repository

```bash
git clone https://github.com/zubair123-developer/Academic-Workload-Planner.git
cd Academic-Workload-Planner
```

Alternatively, extract the submitted ZIP file and open the project folder in VS Code.

### Step 2: Install Dependencies

Open a terminal inside the project folder.

```cmd
python -m pip install -r requirements.txt
```

An isolated Python virtual environment is recommended but is not mandatory.

### Step 3: Configure JWT Secret

For Windows Command Prompt:

```cmd
copy .env.example .env
```

Generate a secure random secret:

```cmd
python -c "import secrets; print(secrets.token_hex(32))"
```

Open the `.env` file and replace the placeholder JWT secret with the generated value.

Never upload or share the private `.env` file.

### Step 4: Initialize the Database

```cmd
python backend/database.py
```

### Step 5: Generate Demonstration Data

```cmd
python seed_demo.py
```

### Step 6: Start the Backend

In the first terminal:

```cmd
python backend/app.py
```

Backend health check:

http://127.0.0.1:5000/api/health

Keep the backend terminal running.

### Step 7: Start the Frontend

Open a second terminal inside the project folder:

```cmd
python -m streamlit run frontend/streamlit_app.py
```

Access the application:

http://localhost:8501

Both backend and frontend must remain running during application usage.

## 8. Demonstration Accounts

| Username | Password |
|---|---|
| demo_alice | Demo@12345 |
| demo_bob | Demo@12345 |

The demonstration dataset contains:

- Two student accounts.
- Six courses per student.
- Eight to twelve tasks per course.
- Academic deadlines and estimated effort.
- Sample task priorities and study planning data.

Users can also register their own accounts and enter their own academic information.

These accounts are intended only for educational demonstrations.

## 9. Database Management

SQLite is used for local data persistence.

The application manages the following main entities:

- Users
- Courses
- Tasks
- Task dependencies
- Study availability

Database relationships and ownership checks help maintain data integrity and prevent unauthorized access.

The submitted package does not contain the original private database. A clean demonstration database can be generated using `seed_demo.py`.

Existing databases should be backed up before replacement. Older database schemas may not be compatible with the updated implementation.

## 10. API Reference

All protected endpoints require:

```text
Authorization: Bearer <JWT>
```

Registration, login and health-check endpoints are publicly accessible.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Backend health check |
| POST | `/api/register` | Register a student |
| POST | `/api/login` | Authenticate and issue JWT |
| GET | `/api/profile` | Current user profile |
| GET, POST | `/api/courses` | List and create courses |
| PUT, DELETE | `/api/courses/{id}` | Update and delete courses |
| GET, POST | `/api/tasks` | List and create tasks |
| GET, PUT, DELETE | `/api/tasks/{id}` | Retrieve, update and delete tasks |
| GET, POST, DELETE | `/api/tasks/{id}/dependencies` | Manage prerequisites |
| GET, POST | `/api/availability` | Manage daily study availability |
| GET | `/api/priorities` | Calculate task priority rankings |
| GET | `/api/analytics` | Retrieve progress analytics |
| GET | `/api/schedule?days=30` | Generate study schedule and conflict reports |

### Example Task Request

```json
{
  "course_id": 1,
  "title": "Complete OS Report",
  "task_type": "Project",
  "due_date": "2026-12-24",
  "importance": 5,
  "estimated_hours": 5
}
```

## 11. Smart Priority Calculation

The application calculates task priority using three factors:

- U: Urgency
- I: Importance
- E: Estimated effort

The priority formula is:

```text
Priority Score = (50 × U) + (10 × I) + (5 × E)
```

Urgency before the deadline:

```text
U = 1 / (days_to_due + 1)
```

Urgency after the deadline:

```text
U = 1 + overdue_days
```

Normalized effort:

```text
E = min(remaining_hours / 8, 1)
```

Tasks with higher calculated priority scores receive greater scheduling preference.

## 12. Study Schedule Generation

The system uses a greedy scheduling heuristic.

The scheduling process:

1. Retrieve pending academic tasks.
2. Calculate task priority scores.
3. Check task deadlines and prerequisites.
4. Determine available daily study hours.
5. Allocate eligible tasks according to priority and capacity.
6. Report tasks that cannot be scheduled.

The scheduler considers daily capacity, deadlines, remaining effort and task dependencies.

The algorithm provides practical schedule recommendations but does not guarantee a globally optimal schedule.

## 13. Authentication and Security

The application implements:

- Password hashing.
- Signed JWT authentication.
- Token signature and expiry validation.
- Protected backend endpoints.
- User ownership verification.
- Unauthorized access prevention.
- Logout and local session clearing.
- Input validation.
- Isolated user records.

Private JWT secrets and databases are excluded from version control.

The automated testing environment uses a separate test-only JWT secret.

This application is designed as a local educational prototype rather than a production commercial system.

## 14. Software Testing

The project uses Pytest for automated unit and integration testing.

### Unit Testing

Unit testing covers planning logic, including:

- Priority calculation.
- Workload analysis.
- Dependency validation.
- Study schedule generation.
- Invalid and boundary input handling.

### Integration Testing

Integration testing covers application workflows, including:

- Account registration and login.
- Course and task CRUD operations.
- User-data isolation.
- Task dependencies.
- Schedule generation.
- JWT token security.

### Run Automated Tests

Open a terminal inside the project folder:

```cmd
python -m pytest -q
```

### Verified Local Test Results

```text
............... [100%]
15 passed in 4.22s
```

## 15. GitHub Repository and Continuous Integration

**GitHub Repository:**

https://github.com/zubair123-developer/Academic-Workload-Planner

**GitHub Actions:**

https://github.com/zubair123-developer/Academic-Workload-Planner/actions

The project uses Git for version control and GitHub Actions for automated Continuous Integration.

The workflow is configured in:

```text
.github/workflows/tests.yml
```

The workflow runs on pushes and pull requests.

### CI Pipeline Process

1. Checkout the project source code.
2. Set up the Python environment.
3. Install dependencies from `requirements.txt`.
4. Execute automated unit and integration tests.
5. Report test execution results.

### Verified GitHub CI Test Results

```text
............... [100%]
15 passed in 1.44s
```

### Automated Testing Summary

| Testing Metric | Local Testing | GitHub CI |
|---|---|---|
| Total tests | 15 | 15 |
| Passed | 15 | 15 |
| Failed | 0 | 0 |
| Python test warnings | 0 | 0 |
| Test execution time | 4.22 seconds | 1.44 seconds |
| Success rate | 100% | 100% |

### CI Execution Evidence

| Parameter | Result |
|---|---|
| Workflow | Python CI tests |
| Workflow run | #1 |
| Branch | main |
| Commit ID | 4620d33 |
| Trigger | Git push |
| Total workflow duration | 34 seconds |
| Test job duration | 26 seconds |
| Final status | Success |

A Node.js deprecation warning was reported by GitHub Actions. It did not affect the Python test results or successful workflow execution.

This project implements Continuous Integration only. Continuous Deployment and cloud deployment are outside the semester project scope.

## 16. Testing Evidence

The following screenshots provide evidence of local testing and successful GitHub Actions execution:

### Local Automated Testing

![Local Test Results](evidence/Local_Test_Results.jpg)

### GitHub Actions Successful Workflow

![GitHub CI Success](evidence/GitHub_CI_Success.png)

### GitHub Actions Automated Test Results

![GitHub CI Test Results](evidence/GitHub_CI_Test_Results.png)

## 17. Project Documentation

The project includes the following software engineering documents:

| Document | File |
|---|---|
| Software Requirements Specification | [SRS](docs/SRS.md) |
| Software Design Specification | [SDS](docs/SDS.md) |
| Software Test Specification | [STS](docs/STS.md) |
| Demonstration and Viva Guide | [Demo and Viva](docs/DEMO_AND_VIVA.md) |
| Submission Checklist | [Checklist](SUBMISSION_CHECKLIST.md) |

## 18. Project Scope and Limitations

### In Scope

- Local multi-user academic workload planning.
- Course and task management.
- JWT authentication and authorization.
- Priority calculation.
- Workload and conflict analysis.
- Study schedule recommendations.
- Task dependency management.
- Progress analytics.
- Automated testing.
- GitHub Actions Continuous Integration.

### Out of Scope

- Cloud deployment.
- Continuous Deployment.
- Third-party API integrations.
- Advanced artificial intelligence or machine learning.
- Native mobile applications.
- Commercial production deployment.

## 19. Conclusion

The Academic Workload Planner demonstrates the practical application of software engineering principles through requirements analysis, modular software design, implementation, database management, authentication and automated testing.

The application is designed to help students organize academic tasks, manage study time, identify workload conflicts and monitor their progress.

All 15 implemented automated tests passed successfully in both the local development environment and GitHub Actions CI environment.

## 20. Acknowledgment

We would like to thank our instructor, Abdul Muqtadar, for his guidance and support throughout the Software Engineering semester project.

**Developed by BSCS-5B students — SZABIST University Larkana.**

- Zubair Karim — 2412198
- Musawir Shaikh — 2412104
- Arshan Ali — 2412163