from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from app.database.connection import get_db
from app.models.project import Project
from app.models.session import TestingSession
from app.models.test_case import TestCase
from app.models.execution import TestExecution
from app.models.analysis import TestAnalysis
from app.schemas.dashboard import (
    DashboardResponse,
    DashboardStats,
    ExecutionDistribution,
    ClassificationDistribution,
    DurationComparison,
    HistoryTrendPoint
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/stats", response_model=DashboardResponse)
def get_dashboard_data(db: Session = Depends(get_db)):
    """Computes and returns all metrics and chart series computed directly from PostgreSQL."""
    total_projects = db.query(func.count(Project.id)).scalar() or 0
    total_sessions = db.query(func.count(TestingSession.id)).scalar() or 0
    total_cases = db.query(func.count(TestCase.id)).scalar() or 0
    total_executions = db.query(func.count(TestExecution.id)).scalar() or 0

    # Get latest analyses across test cases
    # Group by classification in test_analyses
    analyses = db.query(TestAnalysis).all()
    stable_count = sum(1 for a in analyses if a.classification == "Stable Passing Test")
    flaky_count = sum(1 for a in analyses if a.classification == "Suspected Flaky Test")
    failing_count = sum(1 for a in analyses if a.classification == "Consistently Failing Test")
    insufficient_count = sum(1 for a in analyses if a.classification == "Insufficient Data")

    stats = DashboardStats(
        total_projects=total_projects,
        total_testing_sessions=total_sessions,
        total_test_cases=total_cases,
        total_test_executions=total_executions,
        stable_tests=stable_count,
        suspected_flaky_tests=flaky_count,
        consistently_failed_tests=failing_count,
        insufficient_data_tests=insufficient_count
    )

    # Executions breakdown
    executions = db.query(TestExecution.status, func.count(TestExecution.id)).group_by(TestExecution.status).all()
    exec_dict = {status: count for status, count in executions}
    passed_runs = exec_dict.get("passed", 0)
    failed_runs = exec_dict.get("failed", 0) + exec_dict.get("error", 0)
    interrupted_runs = exec_dict.get("interrupted", 0)
    other_runs = total_executions - (passed_runs + failed_runs + interrupted_runs)

    execution_distribution = ExecutionDistribution(
        passed=passed_runs,
        failed=failed_runs,
        interrupted=interrupted_runs,
        other=max(0, other_runs)
    )

    # Classification distribution for pie chart
    classification_distribution = [
        ClassificationDistribution(name="Stable Passing", count=stable_count, color="#10b981"),
        ClassificationDistribution(name="Suspected Flaky", count=flaky_count, color="#f59e0b"),
        ClassificationDistribution(name="Consistently Failing", count=failing_count, color="#ef4444"),
        ClassificationDistribution(name="Insufficient Data", count=insufficient_count, color="#6b7280"),
    ]

    # Duration comparison (top 10 tests by avg duration or variance)
    duration_comparisons = []
    top_analyses = db.query(TestAnalysis).order_by(desc(TestAnalysis.average_duration)).limit(8).all()
    for a in top_analyses:
        tc = db.query(TestCase).filter(TestCase.id == a.test_case_id).first()
        short_name = tc.test_name.split("::")[-1] if tc else "Unknown"
        duration_comparisons.append(DurationComparison(
            test_name=short_name,
            avg_duration=round(a.average_duration, 3),
            max_duration=round(a.average_duration + a.duration_variation, 3),
            min_duration=round(max(0.0, a.average_duration - a.duration_variation), 3)
        ))

    # History trends across recent completed sessions
    recent_completed_sessions = db.query(TestingSession).filter(
        TestingSession.session_status == "completed"
    ).order_by(TestingSession.started_at.asc()).limit(10).all()

    history_trends = []
    for s in recent_completed_sessions:
        s_execs = db.query(TestExecution).filter(TestExecution.session_id == s.id).all()
        s_analyses = db.query(TestAnalysis).filter(TestAnalysis.session_id == s.id).all()
        p_cnt = sum(1 for e in s_execs if e.status == "passed")
        f_cnt = sum(1 for e in s_execs if e.status in ("failed", "error"))
        flk_cnt = sum(1 for a in s_analyses if a.classification == "Suspected Flaky Test")
        date_str = s.started_at.strftime("%b %d %H:%M") if s.started_at else s.id[:6]
        history_trends.append(HistoryTrendPoint(
            session_id=s.id[:8],
            session_date=date_str,
            passed=p_cnt,
            failed=f_cnt,
            flaky=flk_cnt
        ))

    # Recent testing sessions table
    recent_sessions_db = db.query(TestingSession).order_by(desc(TestingSession.started_at)).limit(6).all()
    recent_sessions = []
    for s in recent_sessions_db:
        proj = db.query(Project).filter(Project.id == s.project_id).first()
        s_analyses = db.query(TestAnalysis).filter(TestAnalysis.session_id == s.id).all()
        s_flaky = sum(1 for a in s_analyses if a.classification == "Suspected Flaky Test")
        s_failed = sum(1 for a in s_analyses if a.classification == "Consistently Failing Test")
        recent_sessions.append({
            "id": s.id,
            "project_id": s.project_id,
            "project_name": proj.project_name if proj else "Unknown",
            "framework": proj.detected_framework if proj else "unknown",
            "repetition_count": s.repetition_count,
            "status": s.session_status,
            "total_tests": s.total_tests,
            "flaky_count": s_flaky,
            "failed_count": s_failed,
            "started_at": s.started_at.isoformat() if s.started_at else None,
            "completed_at": s.completed_at.isoformat() if s.completed_at else None
        })

    return DashboardResponse(
        stats=stats,
        execution_distribution=execution_distribution,
        classification_distribution=classification_distribution,
        duration_comparisons=duration_comparisons,
        history_trends=history_trends,
        recent_sessions=recent_sessions
    )
