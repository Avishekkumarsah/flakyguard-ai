from datetime import datetime
from pydantic import BaseModel, Field

class ProjectBase(BaseModel):
    project_name: str
    original_filename: str

class ProjectCreate(ProjectBase):
    pass

class ProjectResponse(BaseModel):
    id: str
    project_name: str
    original_filename: str
    extracted_path: str
    detected_language: str
    detected_framework: str
    upload_status: str
    created_at: datetime
    test_file_count: int = 0
    total_test_cases: int = 0

    class Config:
        from_attributes = True

class ProjectDetailResponse(ProjectResponse):
    test_files: list[str] = Field(default_factory=list)
    structure_summary: dict = Field(default_factory=dict)
