import os
import sys

# Ensure backend root directory is in sys.path
backend_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.db.session import SessionLocal
from app.ai.forecaster import generate_forecasts


def main():
    print("======================================================")
    print("RUNNING CIVICPULSE AI PROPHET FORECASTING JOB")
    print("======================================================")
    db = SessionLocal()
    try:
        forecasts = generate_forecasts(db, forecast_days=14)
        print(f"Job completed. Successfully generated {len(forecasts)} volume predictions across zones and categories.")
        if forecasts:
            sample = forecasts[:3]
            print("Sample Predictions:")
            for s in sample:
                print(f" -> {s['category']} in {s['zone_name']} on {s['forecast_date']}: {s['predicted_count']} complaints ({s['model_version']})")
        print("======================================================")
    except Exception as e:
        print(f"[ERROR] Prophet forecasting job failed: {e}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
