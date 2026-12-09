# AI-Based Flaky Test Detection System

A production-grade, full-stack platform for automated software testing, repeated execution, AI/ML-driven flaky test detection, root-cause failure analysis, and PDF report generation.

---

## 1. Project Overview

Flaky tests pass and fail intermittently without any changes to the underlying code. This system automates the process of discovering tests from uploaded project ZIP archives, running them repeatedly in isolated sandboxes (5, 10, or 20 cycles), recording execution telemetry into PostgreSQL, performing hybrid AI/ML anomaly detection (Isolation Forest & result variance), and generating diagnostic PDF reports.

---

## 2. Technologies Used

### Frontend
- **React.js 18+** with TypeScript
- **Vite** (bundler & dev proxy)
- **Tailwind CSS** (dark navy software engineering UI)
- **Lucide React** (icons)
- **Recharts** (interactive telemetry charts)

### Backend
- **Python 3.10+ / 3.11+**
- **FastAPI** (asynchronous REST APIs, Swagger docs at `/api/docs`)
- **SQLAlchemy 2.0 ORM** (strict PostgreSQL connection)
- **Pydantic v2** & **Pydantic Settings** (typed validation)
- **Docker SDK for Python** (container isolation & sandboxing)

### Database
- **PostgreSQL 16** (relational schema with foreign keys, indexes, and cascades)
- **No SQLite fallback**

### AI / ML & Diagnostics
- **Scikit-learn** (`IsolationForest` anomaly detector)
- **Pandas** & **NumPy** (execution feature extraction & variance metrics)
- **Rule-based & Regex Root Cause Diagnostic Engine** (categorizing Timeout, Network, Database, Dependency, Assertion, File, Environment, and Exception failures)

### Test Execution & Adapters
- **Pytest** (JUnit XML parser `--junitxml`)
- **Jest** (JSON reporter parser `--json`)
- **Vitest** (JSON / JUnit reporter parser `--reporter=json`)
- **ReportLab** (PDF document generation)

---

## 3. Project Folder Structure

```
AI-Flaky-Test-Detection/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── layouts/
│   │   │   └── MainLayout.tsx
│   │   ├── pages/
│   │   │   ├── DashboardPage.tsx
│   │   │   ├── UploadProjectPage.tsx
│   │   │   ├── ProjectDetailsPage.tsx
│   │   │   ├── RunTestingPage.tsx
│   │   │   ├── TestingResultsPage.tsx
│   │   │   ├── TestDetailsPage.tsx
│   │   │   └── TestingHistoryPage.tsx
│   │   ├── services/
│   │   │   └── api.ts
│   │   ├── types/
│   │   │   └── index.ts
│   │   ├── App.tsx
│   │   ├── index.css
│   │   └── main.tsx
│   ├── public/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
│
├── backend/
│   ├── app/
│   │   ├── adapters/
│   │   │   ├── base_adapter.py
│   │   │   ├── pytest_adapter.py
│   │   │   ├── jest_adapter.py
│   │   │   └── vitest_adapter.py
│   │   ├── api/
│   │   │   ├── projects.py
│   │   │   ├── test_runs.py
│   │   │   ├── analysis.py
│   │   │   ├── reports.py
│   │   │   └── dashboard.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── database/
│   │   │   └── connection.py
│   │   ├── models/
│   │   │   ├── project.py
│   │   │   ├── session.py
│   │   │   ├── test_case.py
│   │   │   ├── execution.py
│   │   │   └── analysis.py
│   │   ├── schemas/
│   │   │   ├── project.py
│   │   │   ├── session.py
│   │   │   ├── test_case.py
│   │   │   ├── execution.py
│   │   │   ├── analysis.py
│   │   │   └── dashboard.py
│   │   ├── services/
│   │   │   ├── upload_service.py
│   │   │   ├── project_analyzer.py
│   │   │   ├── test_discovery.py
│   │   │   ├── docker_runner.py
│   │   │   ├── test_executor.py
│   │   │   ├── history_service.py
│   │   │   ├── flaky_detector.py
│   │   │   ├── failure_analyzer.py
│   │   │   └── report_service.py
│   │   └── main.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── storage/
│   ├── uploads/
│   ├── extracted/
│   └── reports/
│
├── docker/
│   └── runner/
│       ├── Dockerfile.python
│       └── Dockerfile.node
│
├── database/
│   └── init.sql
│
├── sample_projects/
│   ├── sample_stable/
│   ├── sample_flaky/
│   ├── sample_failing/
│   ├── sample_no_tests/
│   ├── sample_stable.zip
│   ├── sample_flaky.zip
│   ├── sample_failing.zip
│   └── sample_no_tests.zip
│
├── docker-compose.yml
├── .env.example
├── .env
├── .gitignore
└── README.md
```

---

## 4. Database Setup Instructions (PostgreSQL)

The system requires PostgreSQL 16+.

1. Create the database:
```sql
CREATE DATABASE flaky_test_db;
```

2. Initialize the schema using `database/init.sql`:
```bash
psql -U postgres -h 127.0.0.1 -p 5432 -d flaky_test_db -f database/init.sql
```

3. Update the `.env` file with your PostgreSQL connection URL:
```env
DATABASE_URL=postgresql://postgres:password@127.0.0.1:5432/flaky_test_db
```

---

## 5. Docker Setup Instructions

### Option A: Running with Docker Compose
To run the entire system (PostgreSQL database, FastAPI backend, and React Vite frontend) in Docker:

```bash
# Build and start all services
docker-compose up --build -d

# Check running services
docker-compose ps
```

The services will be available at:
- Frontend: `http://localhost:5173`
- Backend API & Swagger: `http://localhost:8000/api/docs`
- PostgreSQL: `localhost:5432`

### Option B: Building Runner Images for Test Isolation
To pre-build isolated runner images used by the Docker runner:
```bash
# Build Python runner
docker build -t flaky-runner-python:latest -f docker/runner/Dockerfile.python .

# Build Node.js runner
docker build -t flaky-runner-node:latest -f docker/runner/Dockerfile.node .
```

---

## 6. Local Development & Exact Startup Commands

### Step 1: Install Backend Dependencies
```bash
cd backend
python -m pip install -r requirements.txt
```

### Step 2: Install Frontend Dependencies
```bash
cd frontend
npm install
```

### Step 3: Start the Backend Server
```bash
# From workspace root:
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```
API Documentation will be live at: `http://127.0.0.1:8000/api/docs`.

### Step 4: Start the Frontend Application
```bash
cd frontend
npm run dev
```
Open your browser at: `http://localhost:5173`.

---

## 7. How to Use the Application (Step-by-Step)

### A. Upload a Project
1. Open `http://localhost:5173`.
2. Click **"Upload New Project"** or navigate to `/upload`.
3. Drag and drop or browse to select a project ZIP file.
   *(You can use any of the pre-packaged fixtures in `sample_projects/*.zip`)*:
   - `sample_stable.zip` (consistently passing tests)
   - `sample_flaky.zip` (intermittent simulated timeout)
   - `sample_failing.zip` (consistently failing assertion)
   - `sample_no_tests.zip` (project without test files)
4. Click **"Upload & Analyze Project"**.
5. The system validates against Zip Slip traversal attacks, safely unpacks into isolated storage, discovers test files statically via AST/regex, and displays project metadata.

### B. Perform Automatic Repeated Testing
1. Click **"Configure & Run Repeated Testing"** or navigate to `/projects/<project_id>/run`.
2. Select your desired repetition count: **5**, **10** (default), or **20** cycles.
3. Click **"Start Automated Test Runs"**.
4. The system triggers an asynchronous background process that runs the test suite repeatedly in an isolated execution sandbox.
5. The frontend displays real-time progress:
   - e.g. *"Execution 3 of 10 completed"* with dynamic progress percentage.
   - An active **"Cancel Test Run"** button allows aborting the session anytime.

### C. View Flaky-Test Analysis & Diagnostic Explanations
1. Once testing completes, the results dashboard categorizes each test into:
   - **Stable Passing Test** (consistent passes)
   - **Suspected Flaky Test** (inconsistent pass/fail outcomes across repetitions)
   - **Consistently Failing Test** (failed across all repetitions)
   - **Insufficient Data** (< 3 executions)
2. Click **"Telemetry & Diagnosis"** or click on any test case to open its **Test Details Page** (`/tests/<test_id>`):
   - **Visual Run Matrix**: Inspect individual runs (`Run 1: PASS`, `Run 2: FAIL`).
   - Click any run badge to inspect stdout, stderr, and failure tracebacks.
   - View **Failure Type** (Timeout, Network, Database, Missing Dependency, Assertion Failure, etc.).
   - Read **Possible Reason** and **Suggested Investigation** guidance.

### D. Download Detailed PDF Report
1. On the **Testing Results Page** (`/sessions/<session_id>`) or **Testing History Page** (`/history`), click the **"Download PDF Report"** button.
2. The backend generates and streams a comprehensive ReportLab PDF containing:
   - Executive testing metrics and pass/fail rates.
   - Suspected flaky test breakdowns with std-dev variance.
   - Consistently failing test list with suggested investigations.
   - Complete inventory table and engineering recommendations.

---

## 8. Known Limitations
- Supported testing frameworks in this release are **Pytest** (Python), **Jest** (JavaScript), and **Vitest** (TypeScript/JavaScript). Projects using other frameworks (e.g., Mocha, JUnit, Cargo) will be identified as unsupported with a clear notification.
- Test suites must declare dependencies in standard package files (`requirements.txt`, `pyproject.toml`, or `package.json`).
