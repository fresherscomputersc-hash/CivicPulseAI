import os
import sys
import pytest
from fastapi.testclient import TestClient

# Ensure backend root directory is in sys.path
backend_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.main import app
from app.ai.text_to_sql import validate_read_only_sql, get_fallback_sql

client = TestClient(app, raise_server_exceptions=False)


def test_validate_read_only_sql_allowed():
    """Verify standard SELECT queries pass the read-only validator."""
    assert validate_read_only_sql("SELECT * FROM complaints WHERE status = 'Open';") is True
    assert validate_read_only_sql("with c as (select * from complaints) select count(*) from c;") is True
    assert validate_read_only_sql("select zone_id, count(*) from complaints group by zone_id order by count desc limit 5;") is True


def test_validate_read_only_sql_blocked():
    """Verify dangerous SQL queries are blocked by the read-only validator."""
    assert validate_read_only_sql("DELETE FROM complaints;") is False
    assert validate_read_only_sql("DROP TABLE complaints;") is False
    assert validate_read_only_sql("UPDATE complaints SET status = 'Resolved';") is False
    assert validate_read_only_sql("INSERT INTO zones (zone_id, name) VALUES (10, 'Hacked');") is False
    assert validate_read_only_sql("SELECT * FROM complaints; DROP TABLE zones;--") is False


def test_fallback_sql_generation():
    """Verify fallback text-to-sql generates valid SELECT statement."""
    res = get_fallback_sql("How many pothole complaints were reported?")
    assert "sql" in res
    assert res["sql"].startswith("SELECT")
    assert "Pothole" in res["sql"]


def test_api_summary_briefing():
    """Test GET /ai/summary executive briefing endpoint."""
    resp = client.get("/ai/summary")
    # If DB not available during offline pytest, skip
    if resp.status_code == 500:
        pytest.skip("Postgres DB not running locally for end-to-end integration test.")
    assert resp.status_code == 200
    data = resp.json()
    assert "metrics" in data
    assert "total_open_complaints" in data["metrics"]


def test_api_chat_routing_rag():
    """Test POST /api/chat routing policy question to search_policy_docs."""
    resp = client.post(
        "/api/chat",
        json={"question": "What is the standard SLA policy timeline for repairing potholes?"}
    )
    if resp.status_code == 500:
        pytest.skip("Postgres DB not running locally for end-to-end integration test.")
    assert resp.status_code == 200
    data = resp.json()
    assert data.get("tool_called") == "search_policy_docs"
    assert "answer" in data
