import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base

class Reel(Base):
    __tablename__ = "reels"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    owner_id = Column(String, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    video_path = Column(String, nullable=False)
    thumbnail_path = Column(String, nullable=True)
    file_size_bytes = Column(Integer, nullable=False)
    duration_seconds = Column(Float, nullable=False)
    width = Column(Integer, default=720)
    height = Column(Integer, default=1280)
    is_vertical = Column(Boolean, default=True)
    transcript = Column(Text, nullable=True)
    subtitles_vtt = Column(Text, nullable=True)
    status = Column(String, default="draft")  # draft, submitted, changes_requested, published, withdrawn
    admin_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    project = relationship("Project", back_populates="reels")
