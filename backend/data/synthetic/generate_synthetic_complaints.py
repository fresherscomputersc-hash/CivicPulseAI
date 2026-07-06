import os
import sys
import json
import random
from datetime import datetime, timedelta

# Ensure backend root directory is in sys.path
backend_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), '..', '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from faker import Faker
from app.db.session import SessionLocal
from app.models import Complaint, ComplaintSource, Zone, Department, Category
from app.ai.prompts import SYNTHETIC_COMPLAINT_PROMPT
from app.core.config import settings

fake = Faker()


def generate_llm_descriptions(category: str, zone_name: str, count: int) -> list:
    """Attempt to generate synthetic complaint descriptions using Groq LLM and centralized prompts."""
    if settings.GROQ_API_KEY in ["", "mock_groq_key", "your_groq_api_key_here"]:
        return []

    try:
        from groq import Groq
        client = Groq(api_key=settings.GROQ_API_KEY)
        prompt = SYNTHETIC_COMPLAINT_PROMPT.format(count=count, category=category, zone_name=zone_name)
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a data generation assistant. Output only JSON array."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1000,
            response_format={"type": "json_object"} if hasattr(client.chat.completions, "create") else None
        )
        content = response.choices[0].message.content
        # Try to parse JSON array from response
        try:
            data = json.loads(content)
            if isinstance(data, list):
                return data
            elif isinstance(data, dict):
                for k, v in data.items():
                    if isinstance(v, list):
                        return v
        except Exception:
            pass
    except Exception as e:
        print(f"Notice: Groq synthetic generation unavailable ({e}). Using fallback generator.")
    return []


def get_fallback_descriptions(category: str, count: int) -> list:
    """Fallback generator using Faker and realistic municipal templates."""
    templates = {
        "Pothole": [
            f"Massive pothole near {fake.street_address()}, vehicles swerving to avoid it.",
            f"Road surface deteriorating rapidly on {fake.street_name()}, severe pothole crater.",
            f"Multiple deep potholes forming along the southbound lane near {fake.street_name()}."
        ],
        "Garbage": [
            f"Trash pileup reported at {fake.street_address()}, attracting pests and smelling bad.",
            f"Overflowing commercial dumpster spilling debris onto public sidewalk on {fake.street_name()}.",
            f"Illegal dumping of construction materials in empty lot near {fake.street_address()}."
        ],
        "Water Leak": [
            f"Underground water pipe leaking on {fake.street_address()}, flooding the gutter.",
            f"Steady stream of water flowing out of storm drain near {fake.street_name()}.",
            f"Low water pressure reported and visible pavement bubbling at {fake.street_address()}."
        ],
        "Streetlight": [
            f"Street lamp completely dark at {fake.street_address()}, creating safety hazard at night.",
            f"Row of three streetlights out along {fake.street_name()} near park entrance.",
            f"Flickering LED streetlight pole outside {fake.street_address()}."
        ],
        "Noise": [
            f"Unbearable construction noise starting before 6 AM at {fake.street_address()}.",
            f"Loud music and crowd noise echoing down {fake.street_name()} late into the night.",
            f"Industrial generator running continuously at high decibel level near {fake.street_address()}."
        ],
        "Safety Hazard": [
            f"Severe sidewalk crack causing trip hazard outside {fake.street_address()}.",
            f"Fallen tree branch hanging precariously over pedestrian crosswalk on {fake.street_name()}.",
            f"Damaged pedestrian crossing signal at intersection of {fake.street_name()} and Main."
        ],
        "Other": [
            f"Graffiti vandalism covering public transit shelter at {fake.street_address()}.",
            f"Overgrown brush blocking stop sign on corner of {fake.street_name()}.",
            f"Public fountain out of order and filled with litter near {fake.street_address()}."
        ]
    }
    cat_templates = templates.get(category, [f"Municipal service request at {fake.street_address()}."])
    results = []
    for _ in range(count):
        tmpl = random.choice(cat_templates)
        results.append(tmpl)
    return results


def generate_synthetic_complaints():
    """Generate ~500 synthetic complaints across categories, zones, and timestamps over the last 90 days."""
    db = SessionLocal()
    try:
        zones = db.query(Zone).all()
        departments = {d.name: d.dept_id for d in db.query(Department).all()}
        categories = db.query(Category).all()

        if not zones or not categories:
            print("Warning: Reference data missing. Please run init_db.py first.")
            return

        print("Generating ~500 synthetic complaint records...")
        total_generated = 0
        now = datetime.utcnow()

        for cat in categories:
            cat_name = cat.name
            dept_id = cat.default_department_id or departments.get("Public Works")
            
            # Generate roughly ~70 complaints per category across the 6 zones (~420-500 total)
            for zone in zones:
                count_per_zone = random.randint(10, 15)
                descriptions = generate_llm_descriptions(cat_name, zone.name, count_per_zone)
                if len(descriptions) < count_per_zone:
                    descriptions.extend(get_fallback_descriptions(cat_name, count_per_zone - len(descriptions)))

                for desc in descriptions[:count_per_zone]:
                    # Randomize coordinates slightly around zone centroid
                    lat = zone.lat + random.uniform(-0.025, 0.025)
                    lon = zone.lon + random.uniform(-0.025, 0.025)
                    
                    days_ago = random.uniform(0, 90)
                    created_at = now - timedelta(days=days_ago)
                    
                    status = random.choice(["Open", "Open", "In Progress", "Resolved", "Resolved"])
                    resolved_at = created_at + timedelta(hours=random.randint(8, 72)) if status == "Resolved" else None
                    urgency = random.randint(1, 7)
                    sentiment = random.choice(["negative", "negative", "neutral"])
                    
                    complaint = Complaint(
                        citizen_name=fake.name() if random.random() > 0.3 else "Anonymous",
                        citizen_contact=fake.email() if random.random() > 0.5 else None,
                        raw_text=desc,
                        category=cat_name,
                        subcategory=f"Synthetic {cat_name} Issue",
                        urgency_score=urgency,
                        sentiment=sentiment,
                        is_emergency=False,
                        ai_summary=f"AI Triage: {cat_name} reported in {zone.name}. Urgency {urgency}/10.",
                        status=status,
                        zone_id=zone.zone_id,
                        department_id=dept_id,
                        lat=lat,
                        lon=lon,
                        source=ComplaintSource.SYNTHETIC,
                        created_at=created_at,
                        resolved_at=resolved_at
                    )
                    db.add(complaint)
                    total_generated += 1

        db.commit()
        print(f"Successfully generated and inserted {total_generated} synthetic complaints.")

    except Exception as e:
        db.rollback()
        print(f"Error generating synthetic complaints: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    generate_synthetic_complaints()
