import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database.connection import Base

class TestAnalysis(Base):
    __tablename__ = "test_analyses"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String(36), ForeignKey("testing_sessions.id", ondelete="CASCADE"), nullable=False)
    test_case_id = Column(String(36), ForeignKey("test_cases.id", ondelete="CASCADE"), nullable=False)
    classification = Column(String(50), nullable=False)  # Stable Passing Test, Suspected Flaky Test, Consistently Failing Test, Insufficient Data, Not Executed
    failure_rate = Column(Float, default=0.0)
    average_duration = Column(Float, default=0.0)
    duration_variation = Column(Float, default=0.0)
    possible_reason = Column(Text, nullable=True)
    suggested_investigation = Column(Text, nullable=True)
    anomaly_score = Column(Float, default=0.0)
    analyzed_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        UniqueConstraint("session_id", "test_case_id", name="uq_session_test_analysis"),
    )

    # Relationships
    session = relationship("TestingSession", back_populates="analyses")
    test_case = relationship("TestCase", back_populates="analyses")
