## GitHub Repository and Continuous Integration (CI)

**GitHub Repository:**  
https://github.com/zubair123-developer/Academic-Workload-Planner

**GitHub Actions:**  
https://github.com/zubair123-developer/Academic-Workload-Planner/actions

The project uses Git for version control and GitHub Actions for automated Continuous Integration. The workflow is configured in `.github/workflows/tests.yml` and runs on pushes and pull requests.

### CI Pipeline Process

1. Checkout the project source code.
2. Set up the Python environment.
3. Install dependencies from `requirements.txt`.
4. Execute automated unit and integration tests.
5. Report test execution results.

### Automated Testing Results

| Testing metric | Local testing | GitHub CI |
|---|---|---|
| Total tests | 15 | 15 |
| Passed | 15 | 15 |
| Failed | 0 | 0 |
| Test warnings | 0 | 0 |
| Test execution time | 4.22 seconds | 1.44 seconds |
| Success rate | 100% | 100% |

### CI Execution Evidence

- Workflow: Python CI tests
- Workflow run: #1
- Branch: main
- Commit ID: 4620d33
- Trigger: Git push
- Total workflow duration: 34 seconds
- Final status: Success

The successful workflow verifies that all 15 automated tests execute successfully in the GitHub Actions environment.

### Testing Evidence Screenshots

- `evidence/Local_Test_Results.jpg`
- `evidence/GitHub_CI_Success.png`
- `evidence/GitHub_CI_Test_Results.png`

A Node.js deprecation warning was reported by GitHub Actions, but it did not affect the Python test results or workflow success.

This project implements Continuous Integration only. Continuous Deployment and cloud deployment are outside the semester project scope.