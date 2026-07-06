import os
import sys

# Ensure backend root directory is in sys.path
backend_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.db.session import SessionLocal
from app.ai.anomaly_detector import detect_anomalies


def main():
    print("======================================================")
    print("RUNNING CIVICPULSE AI ANOMALY DETECTION JOB")
    print("======================================================")
    db = SessionLocal()
    try:
        anomalies = detect_anomalies(db, lookback_days=14, z_threshold=2.5)
        print(f"Job completed. Detected {len(anomalies)} volume spikes/anomalies across city zones.")
        for a in anomalies:
            print(f" -> [ALERT #{a['alert_id']}] {a['message']}")
        print("======================================================")
    except Exception as e:
        print(f"[ERROR] Anomaly detection job failed: {e}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
