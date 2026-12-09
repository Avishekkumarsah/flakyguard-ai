from datetime import datetime
from pydantic import BaseModel

class TestCaseResponse(BaseModel):
    id: str
    project_id: str
    test_name: str
    test_file: str
    framework: str
    created_at: datetime

    class Config:
        from_attributes = True

class DiscoveredTestsResponse(BaseModel):
    project_id: str
    language: str
    framework: str
    total_test_files: int
    total_test_cases: int
    test_cases: list[TestCaseResponse]
    message: str
