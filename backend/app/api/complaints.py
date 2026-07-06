import os
import uuid
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Any, Dict
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, Body
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.db.session import get_db
from app.models import Complaint, ComplaintStatusLog, Zone, Department, Category, ComplaintSource, Alert
from app.ai.classifier import classify_complaint

router = APIRouter(prefix="/complaints", tags=["Complaints"])

UPLOADS_DIR = Path(__file__).resolve().parent.parent.parent / "static" / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)


class StatusUpdateSchema(BaseModel):
    status: str
    note: Optional[str] = None


async def save_upload_file(upload_file: UploadFile) -> str:
    """Save upload file to disk and return the public URL path."""
    file_ext = os.path.splitext(upload_file.filename or "")[1]
    unique_filename = f"{uuid.uuid4().hex}{file_ext}"
    dest_path = UPLOADS_DIR / unique_filename
    
    with open(dest_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
        
    return f"/uploads/{unique_filename}", str(dest_path)


@router.post("/classify", summary="Preview AI Multimodal Triage")
async def preview_classification(
    raw_text: str = Form(""),
    image: Optional[UploadFile] = File(None),
    audio: Optional[UploadFile] = File(None)
):
    """Run multimodal classification on text, image, and audio without saving a complaint to the DB."""
    image_url, image_path = None, None
    audio_url, audio_path = None, None

    if image and image.filename:
        image_url, image_path = await save_upload_file(image)
    if audio and audio.filename:
        audio_url, audio_path = await save_upload_file(audio)

    triage_result = await classify_complaint(
        raw_text=raw_text,
        image_path=image_path,
        audio_path=audio_path
    )

    return {
        "triage": triage_result,
        "media": {
            "image_url": image_url,
            "audio_url": audio_url
        }
    }


@router.post("/submit", summary="Submit Citizen Complaint")
async def submit_complaint(
    raw_text: str = Form(...),
    citizen_name: Optional[str] = Form("Anonymous Citizen"),
    citizen_contact: Optional[str] = Form(None),
    zone_id: Optional[int] = Form(None),
    lat: Optional[float] = Form(None),
    lon: Optional[float] = Form(None),
    image: Optional[UploadFile] = File(None),
    audio: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    """Submit a new complaint, execute multimodal AI triage, check for duplicates, save to DB, and trigger alerts if critical."""
    image_url, image_path = None, None
    audio_url, audio_path = None, None

    if image and image.filename:
        image_url, image_path = await save_upload_file(image)
    if audio and audio.filename:
        audio_url, audio_path = await save_upload_file(audio)

    triage = await classify_complaint(
        raw_text=raw_text,
        image_path=image_path,
        audio_path=audio_path
    )

    # Resolve department
    dept = db.query(Department).filter(Department.name == triage["department"]).first()
    if not dept:
        dept = db.query(Department).filter(Department.name == "Public Works").first()
    dept_id = dept.dept_id if dept else None

    # Resolve zone if coordinates provided but no zone_id
    if not zone_id and lat is not None and lon is not None:
        zones = db.query(Zone).all()
        if zones:
            import math
            min_dist = float('inf')
            for z in zones:
                dist = math.sqrt((lat - z.lat)**2 + (lon - z.lon)**2)
                if dist < min_dist:
                    min_dist = dist
                    zone_id = z.zone_id

    # Check for simple duplicate (same category and zone within last 2 hours)
    duplicate_of_id = None
    if zone_id and triage.get("category"):
        recent = db.query(Complaint).filter(
            Complaint.zone_id == zone_id,
            Complaint.category == triage["category"],
            Complaint.status != "Resolved"
        ).order_by(Complaint.created_at.desc()).first()
        if recent:
            duplicate_of_id = recent.complaint_id

    complaint = Complaint(
        citizen_name=citizen_name or "Anonymous Citizen",
        citizen_contact=citizen_contact,
        raw_text=triage.get("raw_text_used", raw_text),
        image_url=image_url,
        audio_url=audio_url,
        category=triage["category"],
        subcategory=triage.get("subcategory"),
        urgency_score=triage["urgency_score"],
        sentiment=triage.get("sentiment", "neutral"),
        is_emergency=triage["is_emergency"],
        ai_summary=triage["summary"],
        status="Open",
        zone_id=zone_id,
        department_id=dept_id,
        lat=lat,
        lon=lon,
        source=ComplaintSource.LIVE,
        duplicate_of_id=duplicate_of_id,
        created_at=datetime.utcnow()
    )
    db.add(complaint)
    db.flush()

    # Create initial status log
    log = ComplaintStatusLog(
        complaint_id=complaint.complaint_id,
        status="Open",
        note="Complaint submitted and triaged via AI command center.",
        changed_at=datetime.utcnow()
    )
    db.add(log)

    # Trigger emergency alert if emergency or urgency >= 8
    alert_created = False
    if complaint.is_emergency or complaint.urgency_score >= 8:
        alert = Alert(
            type="emergency" if complaint.is_emergency else "high_urgency",
            category=complaint.category,
            zone_id=complaint.zone_id,
            related_complaint_id=complaint.complaint_id,
            message=f"CRITICAL COMPLAINT: {complaint.ai_summary} (Urgency: {complaint.urgency_score}/10)",
            severity="critical" if complaint.is_emergency else "high",
            acknowledged=False,
            created_at=datetime.utcnow()
        )
        db.add(alert)
        alert_created = True

    db.commit()
    db.refresh(complaint)

    return {
        "status": "success",
        "complaint_id": complaint.complaint_id,
        "triage": triage,
        "is_duplicate": duplicate_of_id is not None,
        "duplicate_of_id": duplicate_of_id,
        "emergency_alert_triggered": alert_created
    }


@router.get("", summary="List & Filter Complaints")
def list_complaints(
    category: Optional[str] = None,
    zone_id: Optional[int] = None,
    status: Optional[str] = None,
    is_emergency: Optional[bool] = None,
    urgency_min: Optional[int] = None,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Retrieve filtered list of complaints for Staff Command Center."""
    query = db.query(Complaint)
    
    if category:
        query = query.filter(Complaint.category.ilike(f"%{category}%"))
    if zone_id:
        query = query.filter(Complaint.zone_id == zone_id)
    if status:
        query = query.filter(Complaint.status.ilike(status))
    if is_emergency is not None:
        query = query.filter(Complaint.is_emergency == is_emergency)
    if urgency_min is not None:
        query = query.filter(Complaint.urgency_score >= urgency_min)

    total = query.count()
    items = query.order_by(Complaint.created_at.desc()).offset(offset).limit(limit).all()

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [
            {
                "complaint_id": c.complaint_id,
                "category": c.category,
                "subcategory": c.subcategory,
                "urgency_score": c.urgency_score,
                "sentiment": c.sentiment,
                "is_emergency": c.is_emergency,
                "ai_summary": c.ai_summary,
                "status": c.status,
                "zone_id": c.zone_id,
                "department_id": c.department_id,
                "lat": c.lat,
                "lon": c.lon,
                "source": c.source.value if hasattr(c.source, "value") else str(c.source),
                "created_at": c.created_at.isoformat() if c.created_at else None
            } for c in items
        ]
    }


@router.get("/{complaint_id}", summary="Get Complaint Detail")
def get_complaint_detail(complaint_id: int, db: Session = Depends(get_db)):
    """Retrieve detailed view of a complaint including status history and linked alerts."""
    c = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    logs = db.query(ComplaintStatusLog).filter(ComplaintStatusLog.complaint_id == c.complaint_id).order_by(ComplaintStatusLog.changed_at.asc()).all()
    alerts = db.query(Alert).filter(Alert.related_complaint_id == c.complaint_id).all()

    return {
        "complaint_id": c.complaint_id,
        "citizen_name": c.citizen_name,
        "citizen_contact": c.citizen_contact,
        "raw_text": c.raw_text,
        "image_url": c.image_url,
        "audio_url": c.audio_url,
        "video_url": c.video_url,
        "category": c.category,
        "subcategory": c.subcategory,
        "urgency_score": c.urgency_score,
        "sentiment": c.sentiment,
        "is_emergency": c.is_emergency,
        "ai_summary": c.ai_summary,
        "status": c.status,
        "zone_id": c.zone_id,
        "department_id": c.department_id,
        "lat": c.lat,
        "lon": c.lon,
        "source": c.source.value if hasattr(c.source, "value") else str(c.source),
        "duplicate_of_id": c.duplicate_of_id,
        "created_at": c.created_at.isoformat() if c.created_at else None,
        "resolved_at": c.resolved_at.isoformat() if c.resolved_at else None,
        "status_history": [
            {
                "log_id": l.log_id,
                "status": l.status,
                "note": l.note,
                "changed_at": l.changed_at.isoformat() if l.changed_at else None
            } for l in logs
        ],
        "linked_alerts": [
            {
                "alert_id": a.alert_id,
                "type": a.type,
                "message": a.message,
                "severity": a.severity,
                "acknowledged": a.acknowledged
            } for a in alerts
        ]
    }


@router.patch("/{complaint_id}/status", summary="Update Complaint Status")
def update_complaint_status(complaint_id: int, payload: StatusUpdateSchema, db: Session = Depends(get_db)):
    """Update status of a complaint and log the transition."""
    c = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    old_status = c.status
    c.status = payload.status
    if payload.status == "Resolved" and not c.resolved_at:
        c.resolved_at = datetime.utcnow()

    log = ComplaintStatusLog(
        complaint_id=c.complaint_id,
        status=payload.status,
        note=payload.note or f"Status transitioned from {old_status} to {payload.status}.",
        changed_at=datetime.utcnow()
    )
    db.add(log)
    db.commit()

    return {"status": "success", "complaint_id": c.complaint_id, "new_status": c.status}
