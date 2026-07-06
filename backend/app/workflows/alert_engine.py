from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models import Complaint, Alert, Zone
from app.workflows.notifications import send_discord_webhook


def process_complaint_alerts(db: Session, complaint: Complaint) -> Optional[Alert]:
    """Evaluate a citizen complaint for critical severity (emergency or urgency >= 8).
    If triggered, saves a system alert in Postgres and broadcasts a Discord webhook notification.
    """
    if not complaint.is_emergency and complaint.urgency_score < 8:
        return None

    alert_type = "emergency" if complaint.is_emergency else "high_urgency"
    severity = "critical" if complaint.is_emergency else "high"
    
    zone_name = "Citywide"
    if complaint.zone_id:
        z = db.query(Zone).filter(Zone.zone_id == complaint.zone_id).first()
        if z:
            zone_name = z.name

    message = f"[{severity.upper()} COMPLAINT] {complaint.category}: {complaint.ai_summary} (Urgency: {complaint.urgency_score}/10, Zone: {zone_name})"

    alert = Alert(
        type=alert_type,
        category=complaint.category,
        zone_id=complaint.zone_id,
        related_complaint_id=complaint.complaint_id,
        message=message,
        severity=severity,
        acknowledged=False,
        created_at=datetime.utcnow()
    )
    db.add(alert)
    db.flush()

    # Format Discord Webhook Embed
    embed_color = 16711680 if complaint.is_emergency else 16753920 # Red vs Orange
    embed = {
        "title": f"🚨 CivicPulse AI Alert: {alert_type.replace('_', ' ').title()}",
        "description": complaint.ai_summary,
        "color": embed_color,
        "fields": [
            {"name": "Category", "value": str(complaint.category), "inline": True},
            {"name": "Urgency Score", "value": f"{complaint.urgency_score}/10", "inline": True},
            {"name": "Zone", "value": zone_name, "inline": True},
            {"name": "Complaint ID", "value": f"#{complaint.complaint_id}", "inline": True},
            {"name": "Status", "value": str(complaint.status), "inline": True}
        ],
        "footer": {"text": "CivicPulse AI Command Center • Automated Triage Dispatch"}
    }

    send_discord_webhook(f"🚨 **New {severity.upper()} Municipal Request** reported in {zone_name}!", embed=embed)

    db.commit()
    db.refresh(alert)
    return alert


def process_anomaly_alert(db: Session, category: str, zone_id: int, recent_count: int, z_score: float) -> Alert:
    """Create and broadcast an alert for a detected statistical volume surge."""
    zone_name = f"Zone {zone_id}"
    z = db.query(Zone).filter(Zone.zone_id == zone_id).first()
    if z:
        zone_name = z.name

    message = f"[ANOMALY SURGE] {category} volume spike detected in {zone_name} (Recent count: {recent_count}, z-score: {z_score:.2f})."
    
    alert = Alert(
        type="anomaly",
        category=category,
        zone_id=zone_id,
        message=message,
        severity="critical" if z_score >= 4.0 else "high",
        acknowledged=False,
        created_at=datetime.utcnow()
    )
    db.add(alert)
    db.flush()

    embed = {
        "title": "📈 CivicPulse AI Anomaly Surge Detected",
        "description": message,
        "color": 15105570, # Orange-red
        "fields": [
            {"name": "Category", "value": category, "inline": True},
            {"name": "Zone", "value": zone_name, "inline": True},
            {"name": "Z-Score", "value": f"{z_score:.2f}", "inline": True},
            {"name": "Recent Volume", "value": str(recent_count), "inline": True}
        ],
        "footer": {"text": "CivicPulse AI Command Center • Anomaly Monitor"}
    }

    send_discord_webhook(f"📈 **Volume Surge Alert** in {zone_name} for **{category}**!", embed=embed)

    db.commit()
    db.refresh(alert)
    return alert
