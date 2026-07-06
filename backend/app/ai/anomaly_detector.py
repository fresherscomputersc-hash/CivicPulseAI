import math
from datetime import datetime, timedelta
from typing import List, Dict, Any
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.models import Complaint, Alert, Zone


def detect_anomalies(db: Session, lookback_days: int = 14, z_threshold: float = 2.5) -> List[Dict[str, Any]]:
    """Compute rolling z-scores for complaint volumes per category and zone over lookback_days.
    Flags spikes where |z| > z_threshold and generates system alerts in Postgres.
    """
    now = datetime.utcnow()
    start_date = now - timedelta(days=lookback_days)

    # Query daily counts per category and zone
    sql = """
        SELECT 
            category, 
            zone_id, 
            DATE(created_at) as c_date, 
            COUNT(*) as daily_count
        FROM complaints
        WHERE created_at >= :start_date AND zone_id IS NOT NULL AND category IS NOT NULL
        GROUP BY category, zone_id, DATE(created_at)
        ORDER BY c_date ASC;
    """
    result = db.execute(text(sql), {"start_date": start_date})
    rows = result.fetchall()

    # Group series by (category, zone_id)
    series: Dict[tuple, List[int]] = {}
    for r in rows:
        key = (r[0], r[1])
        series.setdefault(key, []).append(r[3])

    detected_anomalies = []
    zones_map = {z.zone_id: z.name for z in db.query(Zone).all()}

    for (cat, z_id), counts in series.items():
        if len(counts) < 2:
            # If only one day exists but count is very high (e.g. injected anomaly of 50), flag it
            if counts[0] >= 20:
                z_score = 5.0
                recent_val = counts[0]
            else:
                continue
        else:
            # All days except the latest act as baseline
            baseline = counts[:-1]
            recent_val = counts[-1]
            
            mean = sum(baseline) / len(baseline)
            variance = sum((x - mean) ** 2 for x in baseline) / len(baseline) if len(baseline) > 1 else 0.0
            std_dev = math.sqrt(variance)

            if std_dev > 0:
                z_score = (recent_val - mean) / std_dev
            else:
                # If baseline was constant and recent val jumped significantly
                z_score = 4.0 if recent_val >= mean + 15 else 0.0

        if z_score >= z_threshold:
            zone_name = zones_map.get(z_id, f"Zone {z_id}")
            msg = f"[ANOMALY SPIKE] Sudden volume surge detected in '{cat}' within {zone_name} (Recent volume: {recent_val}, z-score: {z_score:.2f})."
            
            # Check if an alert for this category and zone was already created within the last 24 hours
            recent_alert = db.query(Alert).filter(
                Alert.type == "anomaly",
                Alert.category == cat,
                Alert.zone_id == z_id,
                Alert.created_at >= now - timedelta(hours=24)
            ).first()

            if not recent_alert:
                alert = Alert(
                    type="anomaly",
                    category=cat,
                    zone_id=z_id,
                    message=msg,
                    severity="high" if z_score < 4.0 else "critical",
                    acknowledged=False,
                    created_at=now
                )
                db.add(alert)
                db.flush()

                # Attempt to send Discord notification if available
                try:
                    from app.workflows.notifications import send_discord_webhook
                    send_discord_webhook(f"🚨 **CivicPulse AI Anomaly Alert**: {msg}")
                except Exception:
                    pass

                detected_anomalies.append({
                    "alert_id": alert.alert_id,
                    "category": cat,
                    "zone_id": z_id,
                    "zone_name": zone_name,
                    "recent_count": recent_val,
                    "z_score": round(z_score, 2),
                    "message": msg
                })

    db.commit()
    return detected_anomalies
