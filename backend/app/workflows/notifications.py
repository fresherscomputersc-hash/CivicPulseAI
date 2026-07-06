import os
import sys
from typing import Optional, Dict, Any
from app.core.config import settings

try:
    import httpx
    HAS_HTTPX = True
except ImportError:
    HAS_HTTPX = False


def send_discord_webhook(message: str, embed: Optional[Dict[str, Any]] = None) -> bool:
    """Send an actual Discord webhook notification using DISCORD_WEBHOOK_URL from .env.
    Includes a console-log fallback if the webhook fails or is not configured.
    """
    url = settings.DISCORD_WEBHOOK_URL

    if not url or url in ["", "your_discord_webhook_url_here", "mock_discord_webhook"]:
        print(f"[CONSOLE FALLBACK NOTIFICATION] Discord Webhook URL not configured.\n -> Message: {message}")
        if embed:
            print(f" -> Embed Details: {embed}")
        return False

    payload: Dict[str, Any] = {"content": message}
    if embed:
        payload["embeds"] = [embed]

    if HAS_HTTPX:
        try:
            with httpx.Client(timeout=5.0) as client:
                resp = client.post(url, json=payload)
                if resp.status_code in [200, 204]:
                    print(f"[DISCORD NOTIFICATION SENT] {message[:60]}...")
                    return True
                else:
                    print(f"[CONSOLE FALLBACK NOTIFICATION] Webhook failed (status {resp.status_code}).\n -> Message: {message}")
                    return False
        except Exception as e:
            print(f"[CONSOLE FALLBACK NOTIFICATION] Webhook request error ({e}).\n -> Message: {message}")
            return False
    else:
        # Fallback to standard urllib if httpx is somehow unavailable
        try:
            import urllib.request
            import json
            req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=5) as response:
                if response.status in [200, 204]:
                    print(f"[DISCORD NOTIFICATION SENT] {message[:60]}...")
                    return True
        except Exception as e:
            print(f"[CONSOLE FALLBACK NOTIFICATION] urllib request error ({e}).\n -> Message: {message}")
            return False

    return False
