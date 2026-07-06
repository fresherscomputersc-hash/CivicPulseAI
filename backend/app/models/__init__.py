import enum
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Text, DateTime,
    ForeignKey, Enum as SQLEnum
)
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from app.db.base import Base


class ComplaintSource(str, enum.Enum):
    REAL = "real"
    SYNTHETIC = "synthetic"
    LIVE = "live"


class Zone(Base):
    __tablename__ = "zones"

    zone_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    lat = Column(Float, nullable=False)
    lon = Column(Float, nullable=False)
    population = Column(Integer, nullable=True)

    complaints = relationship("Complaint", back_populates="zone")
    alerts = relationship("Alert", back_populates="zone")
    forecasts = relationship("Forecast", back_populates="zone")


class Department(Base):
    __tablename__ = "departments"

    dept_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    contact_email = Column(String(255), nullable=True)
    sla_hours = Column(Integer, default=48, nullable=False)

    categories = relationship("Category", back_populates="default_department")
    complaints = relationship("Complaint", back_populates="department")


class Category(Base):
    __tablename__ = "categories"

    category_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    default_department_id = Column(Integer, ForeignKey("departments.dept_id"), nullable=True)

    default_department = relationship("Department", back_populates="categories")


class Complaint(Base):
    __tablename__ = "complaints"

    complaint_id = Column(Integer, primary_key=True, index=True)
    citizen_name = Column(String(150), nullable=True)
    citizen_contact = Column(String(150), nullable=True)
    raw_text = Column(Text, nullable=False)
    image_url = Column(String(500), nullable=True)
    audio_url = Column(String(500), nullable=True)
    video_url = Column(String(500), nullable=True)
    
    category = Column(String(100), nullable=True, index=True)
    subcategory = Column(String(100), nullable=True)
    urgency_score = Column(Integer, default=1, nullable=False)
    sentiment = Column(String(50), default="neutral")
    is_emergency = Column(Boolean, default=False, nullable=False)
    ai_summary = Column(String(500), nullable=True)
    status = Column(String(50), default="Open", index=True)
    
    zone_id = Column(Integer, ForeignKey("zones.zone_id"), nullable=True)
    department_id = Column(Integer, ForeignKey("departments.dept_id"), nullable=True)
    
    lat = Column(Float, nullable=True)
    lon = Column(Float, nullable=True)
    source = Column(SQLEnum(ComplaintSource), default=ComplaintSource.LIVE, nullable=False)
    duplicate_of_id = Column(Integer, ForeignKey("complaints.complaint_id"), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    resolved_at = Column(DateTime, nullable=True)

    zone = relationship("Zone", back_populates="complaints")
    department = relationship("Department", back_populates="complaints")
    status_logs = relationship("ComplaintStatusLog", back_populates="complaint", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="related_complaint")


class ComplaintStatusLog(Base):
    __tablename__ = "complaint_status_log"

    log_id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.complaint_id", ondelete="CASCADE"), nullable=False)
    status = Column(String(50), nullable=False)
    note = Column(Text, nullable=True)
    changed_at = Column(DateTime, default=datetime.utcnow)

    complaint = relationship("Complaint", back_populates="status_logs")


class Alert(Base):
    __tablename__ = "alerts"

    alert_id = Column(Integer, primary_key=True, index=True)
    type = Column(String(50), nullable=False)  # 'emergency', 'anomaly', 'sla_breach'
    category = Column(String(100), nullable=True)
    zone_id = Column(Integer, ForeignKey("zones.zone_id"), nullable=True)
    related_complaint_id = Column(Integer, ForeignKey("complaints.complaint_id"), nullable=True)
    message = Column(Text, nullable=False)
    severity = Column(String(50), default="high")  # 'critical', 'high', 'medium'
    acknowledged = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    zone = relationship("Zone", back_populates="alerts")
    related_complaint = relationship("Complaint", back_populates="alerts")


class Forecast(Base):
    __tablename__ = "forecasts"

    forecast_id = Column(Integer, primary_key=True, index=True)
    category = Column(String(100), nullable=False, index=True)
    zone_id = Column(Integer, ForeignKey("zones.zone_id"), nullable=False, index=True)
    forecast_date = Column(DateTime, nullable=False, index=True)
    predicted_count = Column(Float, nullable=False)
    actual_count = Column(Float, nullable=True)
    model_version = Column(String(50), default="prophet-v1")
    created_at = Column(DateTime, default=datetime.utcnow)

    zone = relationship("Zone", back_populates="forecasts")


class PolicyDoc(Base):
    __tablename__ = "policy_docs"

    doc_id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    source = Column(String(100), default="synthetic")

    chunks = relationship("PolicyChunk", back_populates="doc", cascade="all, delete-orphan")


class PolicyChunk(Base):
    __tablename__ = "policy_chunks"

    chunk_id = Column(Integer, primary_key=True, index=True)
    doc_id = Column(Integer, ForeignKey("policy_docs.doc_id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(1024), nullable=True)

    doc = relationship("PolicyDoc", back_populates="chunks")
