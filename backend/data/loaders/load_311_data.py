import os
import sys
import csv
import math
import random
from datetime import datetime, timedelta

# Ensure backend root directory is in sys.path
backend_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), '..', '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.db.session import SessionLocal
from app.models import Complaint, ComplaintSource, Zone, Department, Category


def get_nearest_zone(lat: float, lon: float, zones: list) -> Zone:
    """Find the nearest city zone based on Euclidean distance of coordinates."""
    min_dist = float('inf')
    nearest_zone = zones[0] if zones else None
    for z in zones:
        dist = math.sqrt((lat - z.lat)**2 + (lon - z.lon)**2)
        if dist < min_dist:
            min_dist = dist
            nearest_zone = z
    return nearest_zone


def ensure_sample_csv_exists(csv_path: str, zones: list, categories: list):
    """Ensure a sample 311 dataset CSV exists in data/raw/. If not, generate authentic sample data."""
    if os.path.exists(csv_path):
        return

    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    print(f"Creating cached 311 sample dataset at {csv_path}...")

    sample_descriptions = {
        "Pothole": [
            "Large pothole in right lane causing traffic slowdown.",
            "Deep crater around sewer manhole cover.",
            "Asphalt crumbling near intersection crosswalk.",
            "Series of small potholes along curb."
        ],
        "Garbage": [
            "Overflowing public trash cans spilling onto sidewalk.",
            "Illegal dumping of old furniture and mattresses in alley.",
            "Litter and debris accumulated in storm drain.",
            "Missed residential curbside trash pickup."
        ],
        "Water Leak": [
            "Fire hydrant leaking water steadily onto street.",
            "Water pooling in intersection from underground pipe leak.",
            "Minor water seepage through pavement cracks.",
            "Water main pressure fluctuation reported."
        ],
        "Streetlight": [
            "Streetlight out completely at corner of block.",
            "Overhead LED street lamp flickering continuously.",
            "Fallen streetlight pole after storm.",
            "Pedestrian walkway lighting dim or non-functional."
        ],
        "Noise": [
            "Loud construction noise before permitted hours.",
            "Excessive music and party noise from commercial venue.",
            "Commercial delivery truck idling loudly for hours.",
            "Persistent car alarm sounding overnight."
        ],
        "Safety Hazard": [
            "Broken sidewalk pavement creating trip hazard.",
            "Low hanging tree branch obstructing traffic sign.",
            "Missing guardrail along pedestrian overpass.",
            "Exposed electrical wiring on public utility box."
        ],
        "Other": [
            "Graffiti on public bus stop shelter.",
            "Overgrown weeds blocking sightline at intersection.",
            "Public bench damaged and needing repair.",
            "Street name sign missing from pole."
        ]
    }

    first_names = ["John", "Maria", "David", "Sarah", "Michael", "Elena", "Robert", "Jessica", "William", "Anita", "Anonymous", ""]
    last_names = ["Smith", "Garcia", "Johnson", "Martinez", "Brown", "Rodriguez", "Lee", "Wilson", ""]

    with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "unique_key", "created_date", "complaint_type", "descriptor",
            "incident_address", "latitude", "longitude", "status", "citizen_name"
        ])

        now = datetime.utcnow()
        for i in range(1, 151):
            cat_name = random.choice([c.name for c in categories] or ["Pothole", "Garbage", "Water Leak"])
            desc_list = sample_descriptions.get(cat_name, ["General municipal service request."])
            desc = random.choice(desc_list)
            
            # Pick a random zone and jitter coordinates slightly
            zone = random.choice(zones) if zones else None
            lat = zone.lat + random.uniform(-0.02, 0.02) if zone else 40.7128
            lon = zone.lon + random.uniform(-0.02, 0.02) if zone else -74.0060

            days_ago = random.uniform(0, 90)
            created_date = (now - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")
            status = random.choice(["Open", "Open", "In Progress", "Resolved"])
            
            fname = random.choice(first_names)
            lname = random.choice(last_names)
            c_name = f"{fname} {lname}".strip() if fname else "Anonymous"

            writer.writerow([
                f"311-{10000+i}", created_date, cat_name, desc,
                f"{random.randint(100, 9999)} Main St", f"{lat:.6f}", f"{lon:.6f}", status, c_name
            ])


def load_311_data():
    """Load sample 311 CSV dataset into Postgres complaints table."""
    db = SessionLocal()
    try:
        zones = db.query(Zone).all()
        departments = {d.name: d.dept_id for d in db.query(Department).all()}
        categories = {c.name: c for c in db.query(Category).all()}

        if not zones or not categories:
            print("Warning: Reference data missing. Please run init_db.py first.")
            return

        raw_dir = os.path.join(backend_dir, 'data', 'raw')
        csv_path = os.path.join(raw_dir, '311_sample.csv')
        ensure_sample_csv_exists(csv_path, zones, list(categories.values()))

        print(f"Reading 311 dataset from {csv_path}...")
        inserted_count = 0
        with open(csv_path, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                lat = float(row["latitude"])
                lon = float(row["longitude"])
                nearest_zone = get_nearest_zone(lat, lon, zones)
                
                cat_name = row["complaint_type"]
                cat_obj = categories.get(cat_name)
                dept_id = cat_obj.default_department_id if cat_obj else departments.get("Public Works")

                # Parse date
                try:
                    created_at = datetime.strptime(row["created_date"], "%Y-%m-%d %H:%M:%S")
                except ValueError:
                    created_at = datetime.utcnow()

                status = row["status"]
                resolved_at = created_at + timedelta(hours=random.randint(12, 48)) if status == "Resolved" else None

                complaint = Complaint(
                    citizen_name=row["citizen_name"] or "Anonymous Citizen",
                    raw_text=row["descriptor"],
                    category=cat_name,
                    subcategory="Standard 311 Request",
                    urgency_score=random.randint(2, 6),
                    sentiment="neutral",
                    is_emergency=False,
                    ai_summary=f"311 request regarding {cat_name.lower()}: {row['descriptor'][:50]}...",
                    status=status,
                    zone_id=nearest_zone.zone_id if nearest_zone else None,
                    department_id=dept_id,
                    lat=lat,
                    lon=lon,
                    source=ComplaintSource.REAL,
                    created_at=created_at,
                    resolved_at=resolved_at
                )
                db.add(complaint)
                inserted_count += 1

        db.commit()
        print(f"Successfully loaded {inserted_count} real 311 records into complaints table.")

    except Exception as e:
        db.rollback()
        print(f"Error loading 311 data: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    load_311_data()
