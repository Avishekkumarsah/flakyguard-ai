from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database.connection import get_db
from app.models.project import Project
from app.models.test_case import TestCase
from app.schemas.project import ProjectResponse, ProjectDetailResponse
from app.schemas.test_case import DiscoveredTestsResponse, TestCaseResponse
from app.services.upload_service import UploadService
from app.services.project_analyzer import ProjectAnalyzer
from app.services.test_discovery import TestDiscoveryService

router = APIRouter(prefix="/projects", tags=["Projects"])

@router.post("/upload", response_model=ProjectResponse)
async def upload_project(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload a complete project ZIP file.
    Safely extracts archive, detects language and framework, and discovers initial tests.
    """
    project = await UploadService.process_project_upload(file, db)

    # Analyze project structure
    analysis = ProjectAnalyzer.analyze_project(Path(project.extracted_path))
    project.detected_language = analysis.language
    project.detected_framework = analysis.framework
    if analysis.test_subpath:
        project.extracted_path = str(Path(project.extracted_path) / analysis.test_subpath)
    project.upload_status = "analyzed"
    db.commit()
    db.refresh(project)

    # Automatically discover initial test cases if supported
    if analysis.is_supported:
        TestDiscoveryService.discover_tests(project, db)

    test_cases = db.query(TestCase).filter(TestCase.project_id == project.id).all()
    test_files = set(tc.test_file for tc in test_cases)

    return ProjectResponse(
        id=project.id,
        project_name=project.project_name,
        original_filename=project.original_filename,
        extracted_path=project.extracted_path,
        detected_language=project.detected_language,
        detected_framework=project.detected_framework,
        upload_status=project.upload_status,
        created_at=project.created_at,
        test_file_count=len(test_files),
        total_test_cases=len(test_cases)
    )

@router.get("", response_model=list[ProjectResponse])
def list_projects(db: Session = Depends(get_db)):
    """List all uploaded projects with test counts."""
    projects = db.query(Project).order_by(desc(Project.created_at)).all()
    result = []
    for p in projects:
        cases = db.query(TestCase).filter(TestCase.project_id == p.id).all()
        files = set(c.test_file for c in cases)
        result.append(ProjectResponse(
            id=p.id,
            project_name=p.project_name,
            original_filename=p.original_filename,
            extracted_path=p.extracted_path,
            detected_language=p.detected_language,
            detected_framework=p.detected_framework,
            upload_status=p.upload_status,
            created_at=p.created_at,
            test_file_count=len(files),
            total_test_cases=len(cases)
        ))
    return result

@router.get("/{project_id}", response_model=ProjectDetailResponse)
def get_project(project_id: str, db: Session = Depends(get_db)):
    """Get detailed information about a specific project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")

    cases = db.query(TestCase).filter(TestCase.project_id == project.id).all()
    files = sorted(list(set(c.test_file for c in cases)))
    
    try:
        analysis = ProjectAnalyzer.analyze_project(Path(project.extracted_path))
        structure_summary = {
            "dependency_files": analysis.dependency_files,
            "test_directories": analysis.test_directories,
            "available_test_commands": analysis.available_test_commands,
            "analysis_message": analysis.message,
            "is_supported": analysis.is_supported
        }
    except Exception as e:
        structure_summary = {
            "dependency_files": [],
            "test_directories": [],
            "available_test_commands": [],
            "analysis_message": f"Project structure notice: {str(e)}",
            "is_supported": project.detected_framework in ["pytest", "jest", "vitest"]
        }

    return ProjectDetailResponse(
        id=project.id,
        project_name=project.project_name,
        original_filename=project.original_filename,
        extracted_path=project.extracted_path,
        detected_language=project.detected_language,
        detected_framework=project.detected_framework,
        upload_status=project.upload_status,
        created_at=project.created_at,
        test_file_count=len(files),
        total_test_cases=len(cases),
        test_files=files,
        structure_summary=structure_summary
    )

@router.get("/{project_id}/tests", response_model=DiscoveredTestsResponse)
def get_project_tests(project_id: str, db: Session = Depends(get_db)):
    """Discover or retrieve discovered tests for a project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")

    test_cases, test_files, msg = TestDiscoveryService.discover_tests(project, db)

    return DiscoveredTestsResponse(
        project_id=project.id,
        language=project.detected_language,
        framework=project.detected_framework,
        total_test_files=len(test_files),
        total_test_cases=len(test_cases),
        test_cases=[TestCaseResponse.model_validate(tc) for tc in test_cases],
        message=msg
    )
