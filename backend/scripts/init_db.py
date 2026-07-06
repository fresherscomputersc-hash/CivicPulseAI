import os
import sys
from sqlalchemy import text
from alembic.config import Config
from alembic import command

# Ensure backend root directory is in sys.path
backend_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.db.session import SessionLocal, engine
from app.db.base import Base
from app.models import Zone, Department, Category


def run_migrations():
    """Run Alembic migrations before seeding data so tables exist."""
    print("Initializing database and running Alembic migrations...")
    alembic_ini_path = os.path.join(backend_dir, 'alembic.ini')
    alembic_dir_path = os.path.join(backend_dir, 'alembic')
    
    try:
        alembic_cfg = Config(alembic_ini_path)
        alembic_cfg.set_main_option("script_location", alembic_dir_path)
        command.upgrade(alembic_cfg, "head")
        print("Alembic migrations applied successfully.")
    except Exception as e:
        print(f"Notice: Alembic upgrade failed ({e}). Falling back to direct extension creation and create_all...")
        with engine.connect() as conn:
            try:
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
                conn.commit()
            except Exception as ext_err:
                print(f"Could not create vector extension directly: {ext_err}")
        Base.metadata.create_all(bind=engine)
        print("Tables created via SQLAlchemy create_all.")


def seed_reference_data():
    """Seed static reference data: zones, departments, and categories."""
    db = SessionLocal()
    try:
        print("Seeding zones...")
        zones_data = [
            {"zone_id": 1, "name": "Downtown", "lat": 40.7128, "lon": -74.0060, "population": 150000},
            {"zone_id": 2, "name": "Midtown", "lat": 40.7549, "lon": -73.9840, "population": 250000},
            {"zone_id": 3, "name": "Uptown", "lat": 40.8075, "lon": -73.9626, "population": 300000},
            {"zone_id": 4, "name": "Queens", "lat": 40.7282, "lon": -73.7949, "population": 400000},
            {"zone_id": 5, "name": "Brooklyn", "lat": 40.6782, "lon": -73.9442, "population": 500000},
            {"zone_id": 6, "name": "Bronx", "lat": 40.8448, "lon": -73.8648, "population": 350000},
        ]
        for z_data in zones_data:
            existing = db.query(Zone).filter(Zone.name == z_data["name"]).first()
            if not existing:
                db.add(Zone(**z_data))
        db.commit()

        print("Seeding departments...")
        depts_data = [
            {"dept_id": 1, "name": "Public Works", "contact_email": "publicworks@civicpulse.gov", "sla_hours": 48},
            {"dept_id": 2, "name": "Sanitation", "contact_email": "sanitation@civicpulse.gov", "sla_hours": 24},
            {"dept_id": 3, "name": "Water Utility", "contact_email": "water@civicpulse.gov", "sla_hours": 12},
            {"dept_id": 4, "name": "Electrical", "contact_email": "electrical@civicpulse.gov", "sla_hours": 24},
            {"dept_id": 5, "name": "Police", "contact_email": "police@civicpulse.gov", "sla_hours": 6},
            {"dept_id": 6, "name": "Parks", "contact_email": "parks@civicpulse.gov", "sla_hours": 72},
        ]
        for d_data in depts_data:
            existing = db.query(Department).filter(Department.name == d_data["name"]).first()
            if not existing:
                db.add(Department(**d_data))
        db.commit()

        print("Seeding categories...")
        # Map category names to default department IDs
        dept_map = {d.name: d.dept_id for d in db.query(Department).all()}
        cats_data = [
            {"category_id": 1, "name": "Pothole", "default_department_id": dept_map.get("Public Works")},
            {"category_id": 2, "name": "Garbage", "default_department_id": dept_map.get("Sanitation")},
            {"category_id": 3, "name": "Water Leak", "default_department_id": dept_map.get("Water Utility")},
            {"category_id": 4, "name": "Streetlight", "default_department_id": dept_map.get("Electrical")},
            {"category_id": 5, "name": "Noise", "default_department_id": dept_map.get("Police")},
            {"category_id": 6, "name": "Safety Hazard", "default_department_id": dept_map.get("Police")},
            {"category_id": 7, "name": "Other", "default_department_id": dept_map.get("Public Works")},
        ]
        for c_data in cats_data:
            existing = db.query(Category).filter(Category.name == c_data["name"]).first()
            if not existing:
                db.add(Category(**c_data))
        db.commit()
        print("Reference data seeded successfully.")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run_migrations()
    seed_reference_data()
