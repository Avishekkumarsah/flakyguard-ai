import asyncio
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database.connection import get_db
from app.models.project import Project
from app.models.session import TestingSession
from app.models.test_case import TestCase
from app.models.execution import TestExecution
from app.models.analysis import TestAnalysis
from app.schemas.session import TestRunCreate, TestingSessionResponse
from app.schemas.execution import TestExecutionResponse
from app.services.test_executor import TestExecutorService
from app.services.history_service import HistoryService

router = APIRouter(tags=["Test Execution"])

@router.post("/projects/{project_id}/test-runs", response_model=TestingSessionResponse)
async def create_test_run(
    project_id: str,
    payload: TestRunCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Start automatic repeated testing session for a project.
    Repetitions: 5, 10, or 20 (default 10).
    Runs as an asynchronous background task.
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")

    # Check if another session for this project is currently running
    active_session = db.query(TestingSession).filter(
        TestingSession.project_id == project_id,
        TestingSession.session_status == "running"
    ).first()
    if active_session:
        raise HTTPException(
            status_code=409,
            detail=f"A testing session ({active_session.id}) is already currently running for this project. Please wait for it to complete or cancel it."
        )

    # Validate repetition count
    if payload.repetition_count not in [5, 10, 20]:
        # Allow default fallback to 10 if invalid
        repetition_count = 10
    else:
        repetition_count = payload.repetition_count

    session_id = str(uuid.uuid4())
    test_session = TestingSession(
        id=session_id,
        project_id=project.id,
        repetition_count=repetition_count,
        session_status="pending",
        total_tests=0,
        completed_tests=0
    )
    db.add(test_session)
    db.commit()
    db.refresh(test_session)

    # Launch background task
    background_tasks.add_task(TestExecutorService.start_repeated_test_run, session_id)

    return TestingSessionResponse(
        id=test_session.id,
        project_id=test_session.project_id,
        repetition_count=test_session.repetition_count,
        session_status=test_session.session_status,
        total_tests=test_session.total_tests,
        completed_tests=test_session.completed_tests,
        started_at=test_session.started_at,
        completed_at=test_session.completed_at,
        progress_percentage=0.0
    )

@router.get("/test-runs/{run_id}", response_model=TestingSessionResponse)
def get_test_run_status(run_id: str, db: Session = Depends(get_db)):
    """Get the live status and progress of a testing session."""
    session = db.query(TestingSession).filter(TestingSession.id == run_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Testing session not found.")

    progress = 0.0
    if session.total_tests > 0:
        progress = round(min(100.0, (session.completed_tests / session.total_tests) * 100.0), 1)

    executions = db.query(TestExecution).filter(TestExecution.session_id == run_id).all()
    analyses = db.query(TestAnalysis).filter(TestAnalysis.session_id == run_id).all()

    passed_cnt = sum(1 for e in executions if e.status == "passed")
    failed_cnt = sum(1 for e in executions if e.status in ("failed", "error"))
    flaky_cnt = sum(1 for a in analyses if a.classification == "Suspected Flaky Test")

    return TestingSessionResponse(
        id=session.id,
        project_id=session.project_id,
        repetition_count=session.repetition_count,
        session_status=session.session_status,
        total_tests=session.total_tests,
        completed_tests=session.completed_tests,
        started_at=session.started_at,
        completed_at=session.completed_at,
        progress_percentage=progress,
        passed_count=passed_cnt,
        failed_count=failed_cnt,
        flaky_count=flaky_cnt
    )

@router.post("/test-runs/{run_id}/cancel")
def cancel_test_run(run_id: str, db: Session = Depends(get_db)):
    """Cancel a running test session."""
    session = db.query(TestingSession).filter(TestingSession.id == run_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Testing session not found.")

    if session.session_status not in ["pending", "running"]:
        return {"message": f"Session status is '{session.session_status}', cancellation not required."}

    TestExecutorService.cancel_session(run_id)
    session.session_status = "cancelled"
    session.completed_at = datetime.now(timezone.utc)
    db.commit()

    return {"message": "Testing session cancellation initiated.", "session_id": run_id}

@router.get("/projects/{project_id}/history")
def get_project_history(project_id: str, db: Session = Depends(get_db)):
    """View previous testing sessions for a project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")

    return HistoryService.get_project_history(project_id, db)

@router.get("/test-runs/{run_id}/results", response_model=list[TestExecutionResponse])
def get_test_run_results(run_id: str, db: Session = Depends(get_db)):
    """Get all individual test execution records for a testing session."""
    session = db.query(TestingSession).filter(TestingSession.id == run_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Testing session not found.")

    executions = (
        db.query(TestExecution, TestCase.test_name, TestCase.test_file)
        .join(TestCase, TestExecution.test_case_id == TestCase.id)
        .filter(TestExecution.session_id == run_id)
        .order_by(TestExecution.execution_number.asc(), TestCase.test_name.asc())
        .all()
    )

    result = []
    for exec_obj, test_name, test_file in executions:
        result.append(TestExecutionResponse(
            id=exec_obj.id,
            session_id=exec_obj.session_id,
            test_case_id=exec_obj.test_case_id,
            test_name=test_name,
            test_file=test_file,
            execution_number=exec_obj.execution_number,
            status=exec_obj.status,
            duration=exec_obj.duration,
            error_message=exec_obj.error_message,
            stdout=exec_obj.stdout,
            stderr=exec_obj.stderr,
            executed_at=exec_obj.executed_at
        ))
    return result
