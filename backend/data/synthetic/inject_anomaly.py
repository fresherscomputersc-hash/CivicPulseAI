import os
import sys
import random
from datetime import datetime, timedelta

# Ensure backend root directory is in sys.path
backend_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), '..', '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.db.session import SessionLocal
from app.models import Complaint, ComplaintSource, Zone, Department, Category


def inject_anomaly():
    """Inject a deliberate spike of 50 'Water Leak' complaints in one zone over a 3-hour window."""
    db = SessionLocal()
    try:
        # Choose Zone 4 (Queens) or first available zone
        target_zone = db.query(Zone).filter(Zone.name == "Queens").first()
        if not target_zone:
            target_zone = db.query(Zone).filter(Zone.zone_id == 4).first() or db.query(Zone).first()

        water_dept = db.query(Department).filter(Department.name == "Water Utility").first()
        dept_id = water_dept.dept_id if water_dept else 3

        if not target_zone:
            print("Warning: No target zone found for anomaly injection. Run init_db.py first.")
            return

        print(f"Injecting deliberate Water Leak anomaly into Zone '{target_zone.name}' (ID {target_zone.zone_id})...")

        # Pick a recent date (yesterday afternoon between 1 PM and 4 PM)
        base_time = datetime.utcnow() - timedelta(days=1)
        base_time = base_time.replace(hour=13, minute=0, second=0, microsecond=0)

        anomaly_descriptions = [
            "Major water main rupture flooding the street rapidly!",
            "Water gushing out from asphalt near intersection, low water pressure in building.",
            "Street completely flooded from underground pipe burst, hazardous driving conditions.",
            "Water main break causing sinkhole formation near crosswalk.",
            "Severe flooding from broken water main, water reaching curb height.",
            "Massive pipe leak bubbling up through roadway pavement."
        ]

        injected_count = 50
        for i in range(injected_count):
            # Jitter timestamp within a 3-hour window (180 minutes)
            minute_offset = random.randint(0, 180)
            created_at = base_time + timedelta(minutes=minute_offset)

            # Jitter coordinates slightly within the zone
            lat = target_zone.lat + random.uniform(-0.01, 0.01)
            lon = target_zone.lon + random.uniform(-0.01, 0.01)

            desc = random.choice(anomaly_descriptions)
            urgency = random.randint(8, 10)  # High urgency for water main break

            complaint = Complaint(
                citizen_name=f"Emergency Caller {i+1}",
                citizen_contact="emergency-report@civicpulse.gov",
                raw_text=f"[ANOMALY SPIKE] {desc}",
                category="Water Leak",
                subcategory="Water Main Rupture / Flood",
                urgency_score=urgency,
                sentiment="negative",
                is_emergency=True,
                ai_summary=f"CRITICAL: Water main break reported in {target_zone.name}. Immediate utility dispatch required.",
                status="Open",
                zone_id=target_zone.zone_id,
                department_id=dept_id,
                lat=lat,
                lon=lon,
                source=ComplaintSource.SYNTHETIC,
                created_at=created_at,
                resolved_at=None
            )
            db.add(complaint)

        db.commit()
        print(f"Successfully injected {injected_count} Water Leak complaints into Zone '{target_zone.name}'.")

    except Exception as e:
        db.rollback()
        print(f"Error injecting anomaly: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    inject_anomaly()
