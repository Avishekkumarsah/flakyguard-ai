import asyncio
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy.orm import Session
from app.core.config import settings
from app.database.connection import SessionLocal
from app.models.project import Project
from app.models.session import TestingSession
from app.models.test_case import TestCase
from app.models.execution import TestExecution
from app.models.analysis import TestAnalysis
from app.services.docker_runner import DockerRunner
from app.services.test_discovery import TestDiscoveryService
from app.services.flaky_detector import FlakyDetector
from app.services.failure_analyzer import FailureAnalyzer

# In-memory tracking of active background session cancellation tokens
ACTIVE_CANCELLATIONS: set[str] = set()

class TestExecutorService:
    @staticmethod
    def cancel_session(session_id: str) -> bool:
        ACTIVE_CANCELLATIONS.add(session_id)
        return True

    @classmethod
    async def start_repeated_test_run(
        cls,
        session_id: str
    ):
        """
        Background task that runs the test suite repetition_count times.
        Uses a dedicated DB session.
        """
        db: Session = SessionLocal()
        try:
            session = db.query(TestingSession).filter(TestingSession.id == session_id).first()
            if not session:
                return

            project = db.query(Project).filter(Project.id == session.project_id).first()
            if not project:
                session.session_status = "failed"
                db.commit()
                return

            adapter = TestDiscoveryService.get_adapter(project.detected_framework)
            if not adapter:
                # Re-check if project has a subfolder with supported test framework (e.g. backend/)
                from app.services.project_analyzer import ProjectAnalyzer
                analysis = ProjectAnalyzer.analyze_project(Path(project.extracted_path))
                if analysis.is_supported:
                    project.detected_language = analysis.language
                    project.detected_framework = analysis.framework
                    if analysis.test_subpath:
                        project.extracted_path = str(Path(project.extracted_path) / analysis.test_subpath)
                    db.commit()
                    adapter = TestDiscoveryService.get_adapter(project.detected_framework)

            if not adapter:
                session.session_status = "failed"
                db.commit()
                return

            project_dir = Path(project.extracted_path)
            runner = DockerRunner()

            # Ensure test cases exist
            db_test_cases = db.query(TestCase).filter(TestCase.project_id == project.id).all()
            if not db_test_cases:
                # Discover if not already discovered
                db_test_cases, _, _ = TestDiscoveryService.discover_tests(project, db)

            session.session_status = "running"
            session.started_at = datetime.now(timezone.utc)
            session.total_tests = len(db_test_cases) * session.repetition_count
            session.completed_tests = 0
            db.commit()

            reps = session.repetition_count
            output_report_file = "flaky_report.xml" if project.detected_framework == "pytest" else "flaky_report.json"
            report_path = project_dir / output_report_file

            for rep_idx in range(1, reps + 1):
                # Check for cancellation request
                if session_id in ACTIVE_CANCELLATIONS:
                    session.session_status = "cancelled"
                    session.completed_at = datetime.now(timezone.utc)
                    db.commit()
                    ACTIVE_CANCELLATIONS.discard(session_id)
                    return

                # Clean up previous report file before next run
                if report_path.exists():
                    try:
                        report_path.unlink()
                    except Exception:
                        pass

                test_cmd = adapter.get_test_command(project_dir, output_file=output_report_file)

                # Run test in isolated environment
                loop = asyncio.get_event_loop()
                exec_res = await loop.run_in_executor(
                    None,
                    runner.run_test,
                    project_dir,
                    test_cmd,
                    project.detected_framework,
                    settings.DEFAULT_TIMEOUT_SECONDS
                )

                # Parse report
                parsed_results = adapter.parse_report(
                    report_path=report_path,
                    raw_stdout=exec_res.stdout,
                    raw_stderr=exec_res.stderr
                )

                # Map parsed results to test cases
                test_case_lookup = {tc.test_name: tc for tc in db_test_cases}
                # Also allow loose matching by simple test name or function name
                simple_lookup = {tc.test_name.split("::")[-1]: tc for tc in db_test_cases}

                recorded_cases = set()
                for pr in parsed_results:
                    matched_tc = test_case_lookup.get(pr.test_name)
                    if not matched_tc:
                        matched_tc = simple_lookup.get(pr.test_name.split("::")[-1])

                    if not matched_tc:
                        # Dynamically register newly discovered test case if not in initial static list
                        matched_tc = TestCase(
                            id=str(uuid.uuid4()),
                            project_id=project.id,
                            test_name=pr.test_name,
                            test_file=pr.test_file,
                            framework=project.detected_framework
                        )
                        db.add(matched_tc)
                        db.commit()
                        db.refresh(matched_tc)
                        db_test_cases.append(matched_tc)
                        test_case_lookup[matched_tc.test_name] = matched_tc

                    status_val = pr.status
                    if exec_res.timed_out:
                        status_val = "interrupted"

                    execution = TestExecution(
                        id=str(uuid.uuid4()),
                        session_id=session.id,
                        test_case_id=matched_tc.id,
                        execution_number=rep_idx,
                        status=status_val,
                        duration=pr.duration,
                        error_message=pr.error_message,
                        stdout=pr.stdout,
                        stderr=pr.stderr,
                        executed_at=datetime.now(timezone.utc)
                    )
                    db.add(execution)
                    recorded_cases.add(matched_tc.id)

                # If some known test cases were missing from report (e.g. runner crashed earlier)
                for tc in db_test_cases:
                    if tc.id not in recorded_cases:
                        missing_exec = TestExecution(
                            id=str(uuid.uuid4()),
                            session_id=session.id,
                            test_case_id=tc.id,
                            execution_number=rep_idx,
                            status="interrupted" if exec_res.timed_out else "error",
                            duration=0.0,
                            error_message="Test was interrupted or did not execute." if exec_res.timed_out else "Test outcome was not produced in runner output.",
                            stdout=exec_res.stdout,
                            stderr=exec_res.stderr,
                            executed_at=datetime.now(timezone.utc)
                        )
                        db.add(missing_exec)

                session.completed_tests = min(session.total_tests, rep_idx * len(db_test_cases))
                db.commit()

            # All repetitions completed! Now perform AI/ML Analysis
            cls._perform_post_session_analysis(session, db_test_cases, db)

            session.session_status = "completed"
            session.completed_at = datetime.now(timezone.utc)
            db.commit()

        except Exception as e:
            if session:
                session.session_status = "failed"
                session.completed_at = datetime.now(timezone.utc)
                db.commit()
        finally:
            ACTIVE_CANCELLATIONS.discard(session_id)
            db.close()

    @classmethod
    def _perform_post_session_analysis(cls, session: TestingSession, test_cases: list[TestCase], db: Session):
        """Runs the hybrid AI/ML detection and failure analysis on all executions in session."""
        # Collect execution records for all test cases in this session
        all_features = []
        tc_executions_map = {}

        for tc in test_cases:
            execs = db.query(TestExecution).filter(
                TestExecution.session_id == session.id,
                TestExecution.test_case_id == tc.id
            ).order_by(TestExecution.execution_number.asc()).all()

            exec_data = [
                {
                    "status": e.status,
                    "duration": e.duration,
                    "error_message": e.error_message,
                    "stdout": e.stdout,
                    "stderr": e.stderr
                }
                for e in execs
            ]
            tc_executions_map[tc.id] = (execs, exec_data)

            # Pre-calculate feature vector for multi-test anomaly detection
            passed = sum(1 for e in exec_data if e["status"] == "passed")
            failed = sum(1 for e in exec_data if e["status"] in ("failed", "error"))
            total = len(exec_data)
            durations = [e["duration"] for e in exec_data if e["duration"] is not None]
            avg_d = sum(durations) / len(durations) if durations else 0.0
            std_d = (sum((d - avg_d) ** 2 for d in durations) / len(durations)) ** 0.5 if durations else 0.0
            all_features.append({
                "failure_rate": (failed / total) if total > 0 else 0.0,
                "duration_mean": avg_d,
                "duration_std": std_d,
                "duration_max": max(durations) if durations else 0.0,
                "duration_min": min(durations) if durations else 0.0,
                "timeout_freq": sum(1 for e in exec_data if "timeout" in str(e["error_message"]).lower()) / total if total > 0 else 0.0,
                "failed_count": failed
            })

        # Now evaluate each test case
        for tc in test_cases:
            execs, exec_data = tc_executions_map.get(tc.id, ([], []))
            analysis_res = FlakyDetector.analyze_test_executions(exec_data, all_features)

            # Analyze failure cause if failed or flaky
            possible_reason = None
            suggested_investigation = None
            if analysis_res.is_flaky or analysis_res.classification == "Consistently Failing Test":
                # Find an execution with an error message
                first_failure = next((e for e in exec_data if e["status"] in ("failed", "error") and e["error_message"]), None)
                if first_failure:
                    diag = FailureAnalyzer.analyze_failure(
                        error_message=first_failure["error_message"],
                        stdout=first_failure.get("stdout", ""),
                        stderr=first_failure.get("stderr", ""),
                        is_flaky=analysis_res.is_flaky
                    )
                    possible_reason = diag.possible_reason
                    suggested_investigation = diag.suggested_investigation
                else:
                    possible_reason = "Test produced failure status without a specific traceback."
                    suggested_investigation = "Inspect runner logs and environment setup."

            analysis_record = TestAnalysis(
                id=str(uuid.uuid4()),
                session_id=session.id,
                test_case_id=tc.id,
                classification=analysis_res.classification,
                failure_rate=analysis_res.failure_rate,
                average_duration=analysis_res.average_duration,
                duration_variation=analysis_res.duration_variation,
                possible_reason=possible_reason,
                suggested_investigation=suggested_investigation,
                anomaly_score=analysis_res.anomaly_score,
                analyzed_at=datetime.now(timezone.utc)
            )
            db.add(analysis_record)

        db.commit()
