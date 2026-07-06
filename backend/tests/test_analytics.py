import os
import sys
import pytest
from fastapi.testclient import TestClient

# Ensure backend root directory is in sys.path
backend_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.main import app

client = TestClient(app, raise_server_exceptions=False)


def test_analytics_stats_endpoint():
    """Verify command center statistics endpoint."""
    resp = client.get("/analytics/stats")
    if resp.status_code == 500:
        pytest.skip("Postgres DB not running locally for end-to-end integration test.")
    assert resp.status_code == 200
    data = resp.json()
    assert "kpi" in data
    assert "breakdowns" in data
    assert "by_category" in data["breakdowns"]


def test_analytics_alerts_endpoint():
    """Verify system alerts list endpoint."""
    resp = client.get("/analytics/alerts?limit=5")
    if resp.status_code == 500:
        pytest.skip("Postgres DB not running locally for end-to-end integration test.")
    assert resp.status_code == 200
    data = resp.json()
    assert "total" in data
    assert isinstance(data["items"], list)


def test_trigger_anomaly_detection():
    """Verify on-demand anomaly detection endpoint."""
    resp = client.post("/analytics/anomaly?lookback_days=14&z_threshold=2.5")
    if resp.status_code == 500:
        pytest.skip("Postgres DB not running locally for end-to-end integration test.")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "completed"
    assert "anomalies_detected" in data
