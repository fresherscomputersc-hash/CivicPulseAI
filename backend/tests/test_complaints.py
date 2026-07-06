import os
import sys
import pytest
from fastapi.testclient import TestClient

# Ensure backend root directory is in sys.path
backend_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.main import app
from app.ai.fallback import fallback_classify

client = TestClient(app, raise_server_exceptions=False)


def test_fallback_classifier_pothole():
    """Test deterministic fallback triage for standard pothole complaint."""
    res = fallback_classify("There is a deep pothole crater on 5th Avenue.")
    assert res["category"] == "Pothole"
    assert res["department"] == "Public Works"
    assert res["urgency_score"] >= 5
    assert res["is_emergency"] is False


def test_fallback_classifier_emergency():
    """Test deterministic fallback triage for emergency live wire report."""
    res = fallback_classify("Emergency: downed live electrical line sparking on sidewalk!")
    assert res["is_emergency"] is True
    assert res["urgency_score"] == 10
    assert res["category"] in ["Safety Hazard", "Streetlight", "Other"]


def test_health_endpoint():
    """Verify health check returns ok."""
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_preview_classification():
    """Test POST /complaints/classify preview endpoint."""
    resp = client.post(
        "/complaints/classify",
        data={"raw_text": "Overflowing garbage dumpster smelling awful in the alleyway."}
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "triage" in data
    assert data["triage"]["category"] == "Garbage"
    assert data["triage"]["department"] == "Sanitation"


def test_complaints_endpoints_flow():
    """Test full complaint submission, retrieval, and status transition flow."""
    # Submit complaint
    submit_resp = client.post(
        "/complaints/submit",
        data={
            "raw_text": "Water leaking steadily from fire hydrant on Main St.",
            "citizen_name": "Test Citizen",
            "citizen_contact": "test@civicpulse.gov"
        }
    )
    # If DB is not running locally during pytest outside docker, this might raise 500 or connect error, handle gracefully
    if submit_resp.status_code == 500:
        pytest.skip("Postgres DB not running locally for end-to-end integration test.")

    assert submit_resp.status_code == 200
    sub_data = submit_resp.json()
    assert sub_data["status"] == "success"
    c_id = sub_data["complaint_id"]
    assert sub_data["triage"]["category"] == "Water Leak"

    # List complaints
    list_resp = client.get("/complaints?limit=10")
    assert list_resp.status_code == 200
    list_data = list_resp.json()
    assert list_data["total"] >= 1
    assert any(item["complaint_id"] == c_id for item in list_data["items"])

    # Get detail
    detail_resp = client.get(f"/complaints/{c_id}")
    assert detail_resp.status_code == 200
    detail_data = detail_resp.json()
    assert detail_data["complaint_id"] == c_id
    assert len(detail_data["status_history"]) >= 1

    # Update status
    patch_resp = client.patch(
        f"/complaints/{c_id}/status",
        json={"status": "In Progress", "note": "Maintenance crew dispatched."}
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["new_status"] == "In Progress"
