from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class TestAnalysisResponse(BaseModel):
    id: str
    session_id: str
    test_case_id: str
    test_name: Optional[str] = None
    test_file: Optional[str] = None
    classification: str
    failure_rate: float
    average_duration: float
    duration_variation: float
    possible_reason: Optional[str] = None
    suggested_investigation: Optional[str] = None
    anomaly_score: float
    analyzed_at: datetime
    total_runs: int = 0
    passed_runs: int = 0
    failed_runs: int = 0
    run_history: list[dict] = []

    class Config:
        from_attributes = True

class SessionAnalysisResponse(BaseModel):
    session_id: str
    project_id: str
    project_name: str
    total_test_cases: int
    total_executions: int
    stable_count: int
    flaky_count: int
    consistently_failing_count: int
    insufficient_data_count: int
    not_executed_count: int
    flaky_rate: float
    analyses: list[TestAnalysisResponse]
