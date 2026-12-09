from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.session import TestingSession
from app.services.report_service import ReportService

router = APIRouter(tags=["Reports"])

@router.get("/test-runs/{run_id}/report")
def download_test_run_report(run_id: str, db: Session = Depends(get_db)):
    """Generate and download a comprehensive PDF report for a testing session."""
    session = db.query(TestingSession).filter(TestingSession.id == run_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Testing session not found.")

    try:
        pdf_path = ReportService.generate_pdf_report(run_id, db)
        if not pdf_path.exists():
            raise HTTPException(status_code=500, detail="PDF report file could not be generated.")

        return FileResponse(
            path=str(pdf_path),
            filename=f"flaky_test_report_{run_id[:8]}.pdf",
            media_type="application/pdf"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF report: {str(e)}")
