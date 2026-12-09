import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database.connection import Base

class TestingSession(Base):
    __tablename__ = "testing_sessions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    repetition_count = Column(Integer, nullable=False, default=10)
    session_status = Column(String(50), nullable=False, default="pending")  # pending, running, completed, failed, cancelled
    total_tests = Column(Integer, nullable=False, default=0)
    completed_tests = Column(Integer, nullable=False, default=0)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    project = relationship("Project", back_populates="testing_sessions")
    executions = relationship("TestExecution", back_populates="session", cascade="all, delete-orphan")
    analyses = relationship("TestAnalysis", back_populates="session", cascade="all, delete-orphan")
