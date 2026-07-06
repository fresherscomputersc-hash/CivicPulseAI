import os
import sys

# Ensure backend root directory is in sys.path
backend_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from scripts.init_db import run_migrations, seed_reference_data
from data.loaders.load_311_data import load_311_data
from data.synthetic.generate_synthetic_complaints import generate_synthetic_complaints
from data.synthetic.inject_anomaly import inject_anomaly
from data.synthetic.generate_policy_docs import generate_policy_docs
from app.db.session import SessionLocal
from app.models import Zone, Department, Category, Complaint, PolicyDoc, PolicyChunk


def run_master_seeding():
    """Master seeding orchestrator running all ingestion tasks in sequence and reporting verification counts."""
    print("======================================================")
    print("STARTING CIVICPULSE AI MASTER DATA SEEDING")
    print("======================================================")

    try:
        print("\n--- STEP 1: Database Initialization & Reference Data ---")
        run_migrations()
        seed_reference_data()

        print("\n--- STEP 2: Ingesting Real 311 Sample Dataset ---")
        load_311_data()

        print("\n--- STEP 3: Generating ~500 Synthetic Citizen Complaints ---")
        generate_synthetic_complaints()

        print("\n--- STEP 4: Injecting Water Leak Anomaly Spike ---")
        inject_anomaly()

        print("\n--- STEP 5: Generating and Embedding Policy SOP Documents ---")
        generate_policy_docs()

        print("\n======================================================")
        print("VERIFYING FINAL DATABASE ROW COUNTS")
        print("======================================================")
        
        db = SessionLocal()
        try:
            z_count = db.query(Zone).count()
            d_count = db.query(Department).count()
            cat_count = db.query(Category).count()
            c_count = db.query(Complaint).count()
            p_count = db.query(PolicyDoc).count()
            chunk_count = db.query(PolicyChunk).count()

            print(f"Zones:             {z_count} rows")
            print(f"Departments:       {d_count} rows")
            print(f"Categories:        {cat_count} rows")
            print(f"Total Complaints:  {c_count} rows")
            print(f"Policy Documents:  {p_count} rows")
            print(f"Policy Chunks:     {chunk_count} rows")
            print("======================================================")
            print("MASTER SEEDING COMPLETED SUCCESSFULLY!")
            print("======================================================")
        finally:
            db.close()

    except Exception as e:
        print(f"\n[ERROR] Master seeding failed at step: {e}")
        sys.exit(1)


if __name__ == "__main__":
    run_master_seeding()
