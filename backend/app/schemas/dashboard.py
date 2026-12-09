from pydantic import BaseModel
from typing import Optional
from app.schemas.session import TestingSessionResponse

class DashboardStats(BaseModel):
    total_projects: int = 0
    total_testing_sessions: int = 0
    total_test_cases: int = 0
    total_test_executions: int = 0
    stable_tests: int = 0
    suspected_flaky_tests: int = 0
    consistently_failed_tests: int = 0
    insufficient_data_tests: int = 0

class ExecutionDistribution(BaseModel):
    passed: int = 0
    failed: int = 0
    interrupted: int = 0
    other: int = 0

class ClassificationDistribution(BaseModel):
    name: str
    count: int
    color: str

class DurationComparison(BaseModel):
    test_name: str
    avg_duration: float
    max_duration: float
    min_duration: float

class HistoryTrendPoint(BaseModel):
    session_id: str
    session_date: str
    passed: int
    failed: int
    flaky: int

class DashboardResponse(BaseModel):
    stats: DashboardStats
    execution_distribution: ExecutionDistribution
    classification_distribution: list[ClassificationDistribution]
    duration_comparisons: list[DurationComparison]
    history_trends: list[HistoryTrendPoint]
    recent_sessions: list[dict]
