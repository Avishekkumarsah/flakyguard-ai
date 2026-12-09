from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class TestExecutionResponse(BaseModel):
    id: str
    session_id: str
    test_case_id: str
    test_name: Optional[str] = None
    test_file: Optional[str] = None
    execution_number: int
    status: str
    duration: float
    error_message: Optional[str] = None
    stdout: Optional[str] = None
    stderr: Optional[str] = None
    executed_at: datetime

    class Config:
        from_attributes = True
