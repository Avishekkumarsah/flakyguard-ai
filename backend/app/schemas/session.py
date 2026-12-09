from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class TestRunCreate(BaseModel):
    repetition_count: int = Field(default=10, ge=1, le=50)

class TestingSessionResponse(BaseModel):
    id: str
    project_id: str
    repetition_count: int
    session_status: str
    total_tests: int
    completed_tests: int
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    progress_percentage: float = 0.0
    passed_count: int = 0
    failed_count: int = 0
    flaky_count: int = 0

    class Config:
        from_attributes = True

class SessionStatusUpdate(BaseModel):
    session_status: str
    completed_tests: int
