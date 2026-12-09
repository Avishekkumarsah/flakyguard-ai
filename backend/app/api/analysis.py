from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.project import Project
from app.models.session import TestingSession
from app.models.test_case import TestCase
from app.models.execution import TestExecution
from app.models.analysis import TestAnalysis
from app.schemas.analysis import SessionAnalysisResponse, TestAnalysisResponse
from app.services.history_service import HistoryService

router = APIRouter(tags=["AI Analysis"])

@router.get("/test-runs/{run_id}/analysis", response_model=SessionAnalysisResponse)
def get_session_analysis(run_id: str, db: Session = Depends(get_db)):
    """Retrieve full AI-based flaky test analysis for a completed testing session."""
    session = db.query(TestingSession).filter(TestingSession.id == run_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Testing session not found.")

    project = db.query(Project).filter(Project.id == session.project_id).first()
    analyses = db.query(TestAnalysis).filter(TestAnalysis.session_id == run_id).all()
    executions = db.query(TestExecution).filter(TestExecution.session_id == run_id).all()

    stable_cnt = sum(1 for a in analyses if a.classification == "Stable Passing Test")
    flaky_cnt = sum(1 for a in analyses if a.classification == "Suspected Flaky Test")
    failing_cnt = sum(1 for a in analyses if a.classification == "Consistently Failing Test")
    insufficient_cnt = sum(1 for a in analyses if a.classification == "Insufficient Data")
    not_exec_cnt = sum(1 for a in analyses if a.classification == "Not Executed")

    # Group executions by test_case_id
    tc_exec_map = {}
    for e in executions:
        tc_exec_map.setdefault(e.test_case_id, []).append(e)

    analysis_items = []
    for a in analyses:
        tc = db.query(TestCase).filter(TestCase.id == a.test_case_id).first()
        tname = tc.test_name if tc else "Unknown Test"
        tfile = tc.test_file if tc else "Unknown File"

        tc_execs = tc_exec_map.get(a.test_case_id, [])
        tc_execs.sort(key=lambda x: x.execution_number)

        passed_runs = sum(1 for e in tc_execs if e.status == "passed")
        failed_runs = sum(1 for e in tc_execs if e.status in ("failed", "error"))

        run_history = [
            {
                "run_number": e.execution_number,
                "status": e.status,
                "duration": e.duration,
                "error_message": e.error_message
            }
            for e in tc_execs
        ]

        analysis_items.append(TestAnalysisResponse(
            id=a.id,
            session_id=a.session_id,
            test_case_id=a.test_case_id,
            test_name=tname,
            test_file=tfile,
            classification=a.classification,
            failure_rate=a.failure_rate,
            average_duration=a.average_duration,
            duration_variation=a.duration_variation,
            possible_reason=a.possible_reason,
            suggested_investigation=a.suggested_investigation,
            anomaly_score=a.anomaly_score,
            analyzed_at=a.analyzed_at,
            total_runs=len(tc_execs),
            passed_runs=passed_runs,
            failed_runs=failed_runs,
            run_history=run_history
        ))

    total_cases = len(analyses)
    flaky_rate = (flaky_cnt / total_cases * 100.0) if total_cases > 0 else 0.0

    return SessionAnalysisResponse(
        session_id=session.id,
        project_id=session.project_id,
        project_name=project.project_name if project else "Unknown",
        total_test_cases=total_cases,
        total_executions=len(executions),
        stable_count=stable_cnt,
        flaky_count=flaky_cnt,
        consistently_failing_count=failing_cnt,
        insufficient_data_count=insufficient_cnt,
        not_executed_count=not_exec_cnt,
        flaky_rate=round(flaky_rate, 1),
        analyses=analysis_items
    )

@router.get("/tests/{test_id}/history")
def get_individual_test_history(test_id: str, db: Session = Depends(get_db)):
    """Retrieve full execution history across all sessions for an individual test."""
    history = HistoryService.get_test_case_history(test_id, db)
    if not history:
        raise HTTPException(status_code=404, detail="Test case not found.")
    return history

@router.get("/tests/{test_id}/analysis")
def get_individual_test_analysis(test_id: str, db: Session = Depends(get_db)):
    """Retrieve the latest analysis and diagnostic explanation for a test case."""
    analysis = db.query(TestAnalysis).filter(
        TestAnalysis.test_case_id == test_id
    ).order_by(TestAnalysis.analyzed_at.desc()).first()

    if not analysis:
        raise HTTPException(status_code=404, detail="No analysis found for this test case.")

    tc = db.query(TestCase).filter(TestCase.id == test_id).first()
    return {
        "analysis_id": analysis.id,
        "test_id": test_id,
        "test_name": tc.test_name if tc else "Unknown",
        "test_file": tc.test_file if tc else "Unknown",
        "classification": analysis.classification,
        "failure_rate": analysis.failure_rate,
        "average_duration": analysis.average_duration,
        "duration_variation": analysis.duration_variation,
        "possible_reason": analysis.possible_reason,
        "suggested_investigation": analysis.suggested_investigation,
        "anomaly_score": analysis.anomaly_score,
        "analyzed_at": analysis.analyzed_at
    }
