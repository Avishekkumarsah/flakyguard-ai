from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from app.models.project import Project
from app.models.session import TestingSession
from app.models.test_case import TestCase
from app.models.execution import TestExecution
from app.models.analysis import TestAnalysis

class HistoryService:
    @staticmethod
    def get_project_history(project_id: str, db: Session) -> list[dict]:
        """Returns history of testing sessions for a project."""
        sessions = db.query(TestingSession).filter(
            TestingSession.project_id == project_id
        ).order_by(desc(TestingSession.started_at)).all()

        history_data = []
        for s in sessions:
            analyses = db.query(TestAnalysis).filter(TestAnalysis.session_id == s.id).all()
            stable_cnt = sum(1 for a in analyses if a.classification == "Stable Passing Test")
            flaky_cnt = sum(1 for a in analyses if a.classification == "Suspected Flaky Test")
            failing_cnt = sum(1 for a in analyses if a.classification == "Consistently Failing Test")

            history_data.append({
                "session_id": s.id,
                "project_id": s.project_id,
                "repetition_count": s.repetition_count,
                "session_status": s.session_status,
                "total_tests": s.total_tests,
                "completed_tests": s.completed_tests,
                "started_at": s.started_at,
                "completed_at": s.completed_at,
                "stable_count": stable_cnt,
                "flaky_count": flaky_cnt,
                "failing_count": failing_cnt,
                "total_cases": len(analyses)
            })
        return history_data

    @staticmethod
    def get_test_case_history(test_case_id: str, db: Session) -> dict:
        """Returns the full execution history and analyses of an individual test case."""
        tc = db.query(TestCase).filter(TestCase.id == test_case_id).first()
        if not tc:
            return {}

        project = db.query(Project).filter(Project.id == tc.project_id).first()

        executions = db.query(TestExecution).filter(
            TestExecution.test_case_id == test_case_id
        ).order_by(desc(TestExecution.executed_at)).all()

        analyses = db.query(TestAnalysis).filter(
            TestAnalysis.test_case_id == test_case_id
        ).order_by(desc(TestAnalysis.analyzed_at)).all()

        latest_analysis = analyses[0] if analyses else None

        passed_runs = sum(1 for e in executions if e.status == "passed")
        failed_runs = sum(1 for e in executions if e.status in ("failed", "error"))
        interrupted_runs = sum(1 for e in executions if e.status == "interrupted")

        return {
            "test_case_id": tc.id,
            "project_id": tc.project_id,
            "project_name": project.project_name if project else "Unknown",
            "test_name": tc.test_name,
            "test_file": tc.test_file,
            "framework": tc.framework,
            "total_runs": len(executions),
            "passed_runs": passed_runs,
            "failed_runs": failed_runs,
            "interrupted_runs": interrupted_runs,
            "failure_rate": (failed_runs / (passed_runs + failed_runs)) if (passed_runs + failed_runs) > 0 else 0.0,
            "latest_classification": latest_analysis.classification if latest_analysis else "Insufficient Data",
            "average_duration": latest_analysis.average_duration if latest_analysis else 0.0,
            "duration_variation": latest_analysis.duration_variation if latest_analysis else 0.0,
            "possible_reason": latest_analysis.possible_reason if latest_analysis else None,
            "suggested_investigation": latest_analysis.suggested_investigation if latest_analysis else None,
            "anomaly_score": latest_analysis.anomaly_score if latest_analysis else 0.0,
            "executions": [
                {
                    "id": e.id,
                    "session_id": e.session_id,
                    "execution_number": e.execution_number,
                    "status": e.status,
                    "duration": e.duration,
                    "error_message": e.error_message,
                    "stdout": e.stdout,
                    "stderr": e.stderr,
                    "executed_at": e.executed_at
                }
                for e in executions
            ]
        }
