import os
import shutil
import uuid
import zipfile
from pathlib import Path
from typing import Union
from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.project import Project

def to_extended_path(p: Union[str, Path]) -> str:
    """
    Converts path to Windows extended-length path format (\\?\\C:\\...)
    to safely support deep nesting and file paths exceeding the 260-character MAX_PATH limit.
    """
    p_str = os.path.abspath(str(p))
    if os.name == 'nt' and not p_str.startswith('\\\\?\\'):
        if p_str.startswith('\\\\'):
            return '\\\\?\\UNC\\' + p_str[2:]
        return '\\\\?\\' + p_str
    return p_str

class SafeZipExtractor:
    @staticmethod
    def extract_safely(zip_path: Path, target_dir: Path) -> list[str]:
        """
        Safely extracts a ZIP archive into target_dir.
        Guarantees protection against:
        - Zip Slip / path traversal attacks
        - Windows 260-character MAX_PATH limitations via extended path prefixes
        - Mixed or Windows-style backslash path separators in ZIP entries
        """
        target_dir = target_dir.resolve()
        target_ext = to_extended_path(target_dir)
        os.makedirs(target_ext, exist_ok=True)
        extracted_files = []

        if not zipfile.is_zipfile(zip_path):
            raise HTTPException(status_code=400, detail="Uploaded file is not a valid or readable ZIP archive.")

        with zipfile.ZipFile(zip_path, "r") as archive:
            namelist = archive.namelist()
            if not namelist:
                raise HTTPException(status_code=400, detail="The uploaded ZIP file is empty.")

            # Validate all members before extraction
            for member_name in namelist:
                # Normalize slashes and strip leading slashes
                clean_name = member_name.replace("\\", "/").lstrip("/")
                if not clean_name:
                    continue

                dest_path = (target_dir / clean_name).resolve()
                try:
                    if os.path.commonpath([str(target_dir), str(dest_path)]) != str(target_dir):
                        raise HTTPException(
                            status_code=400,
                            detail=f"Security alert: ZIP path traversal detected in entry '{member_name}'."
                        )
                except ValueError:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Security alert: Invalid relative path in entry '{member_name}'."
                    )

            # Extract validated members
            for member in archive.infolist():
                clean_name = member.filename.replace("\\", "/").lstrip("/")
                if not clean_name:
                    continue

                dest_path = (target_dir / clean_name).resolve()
                dest_path_ext = to_extended_path(dest_path)

                if member.is_dir() or clean_name.endswith("/"):
                    os.makedirs(dest_path_ext, exist_ok=True)
                else:
                    os.makedirs(os.path.dirname(dest_path_ext), exist_ok=True)
                    with archive.open(member) as source, open(dest_path_ext, "wb") as target:
                        shutil.copyfileobj(source, target)
                    extracted_files.append(str(dest_path))

        return extracted_files


class UploadService:
    @staticmethod
    async def process_project_upload(file: UploadFile, db: Session) -> Project:
        filename = file.filename or "uploaded_project.zip"
        if not filename.lower().endswith(".zip"):
            raise HTTPException(status_code=400, detail="Only ZIP archive files (.zip) are accepted.")

        project_id = str(uuid.uuid4())
        upload_dest = Path(settings.UPLOAD_DIR) / f"{project_id}_{filename}"
        extract_dest = Path(settings.EXTRACTED_DIR) / project_id

        # Stream save file to check size
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        total_size = 0
        try:
            with open(upload_dest, "wb") as buffer:
                while chunk := await file.read(1024 * 1024):  # 1MB chunks
                    total_size += len(chunk)
                    if total_size > max_bytes:
                        raise HTTPException(
                            status_code=413,
                            detail=f"File exceeds maximum upload limit of {settings.MAX_UPLOAD_SIZE_MB}MB."
                        )
                    buffer.write(chunk)
        except Exception as e:
            if upload_dest.exists():
                upload_dest.unlink()
            if isinstance(e, HTTPException):
                raise e
            raise HTTPException(status_code=500, detail=f"Failed to save uploaded file: {str(e)}")

        # Safe extraction
        try:
            SafeZipExtractor.extract_safely(upload_dest, extract_dest)
        except Exception as e:
            if upload_dest.exists():
                upload_dest.unlink()
            if extract_dest.exists():
                shutil.rmtree(to_extended_path(extract_dest), ignore_errors=True)
            if isinstance(e, HTTPException):
                raise e
            raise HTTPException(status_code=400, detail=f"Error extracting ZIP archive: {str(e)}")

        # Check if archive extracted into a single wrapper folder
        extracted_items = list(extract_dest.iterdir())
        actual_project_path = extract_dest
        if len(extracted_items) == 1 and extracted_items[0].is_dir():
            actual_project_path = extracted_items[0]

        project_name = Path(filename).stem
        if project_name.lower().endswith(".tar"):
            project_name = Path(project_name).stem

        # Save metadata to PostgreSQL
        project = Project(
            id=project_id,
            project_name=project_name,
            original_filename=filename,
            extracted_path=str(actual_project_path),
            upload_status="extracted",
            detected_language="unknown",
            detected_framework="unknown"
        )
        db.add(project)
        db.commit()
        db.refresh(project)

        return project
