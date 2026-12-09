import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime
from sqlalchemy.orm import relationship
from app.database.connection import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_name = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    extracted_path = Column(String(512), nullable=False)
    detected_language = Column(String(50), default="unknown")
    detected_framework = Column(String(50), default="unknown")
    upload_status = Column(String(50), default="uploaded")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    testing_sessions = relationship("TestingSession", back_populates="project", cascade="all, delete-orphan")
    test_cases = relationship("TestCase", back_populates="project", cascade="all, delete-orphan")
