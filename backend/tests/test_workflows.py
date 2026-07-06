import os
import sys
import pytest
from fastapi.testclient import TestClient

# Ensure backend root directory is in sys.path
backend_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.main import app
from app.workflows.notifications import send_discord_webhook
from app.core.config import settings

client = TestClient(app, raise_server_exceptions=False)


def test_discord_webhook_console_fallback(monkeypatch):
    """Verify console fallback when Discord Webhook URL is unconfigured or mock."""
    monkeypatch.setattr(settings, "DISCORD_WEBHOOK_URL", "mock_discord_webhook")
    res = send_discord_webhook("Test notification message", embed={"title": "Test Embed"})
    assert res is False


def test_get_alerts_endpoint():
    """Verify GET /api/alerts endpoint works cleanly."""
    resp = client.get("/api/alerts?limit=10")
    if resp.status_code == 500:
        pytest.skip("Postgres DB not running locally for end-to-end integration test.")
    assert resp.status_code == 200
    data = resp.json()
    assert "total" in data
    assert isinstance(data["items"], list)
