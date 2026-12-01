"""Thin client for the already-deployed SpendStory API. No SpendStory code
changes needed — this bot is purely a Telegram-shaped client of the public
HTTP API, same one the web frontend calls."""
from __future__ import annotations

import os
import httpx

SPENDSTORY_URL = os.environ.get(
    "SPENDSTORY_URL", "https://spendpattern-616665622891.asia-south1.run.app"
)


async def analyse(pdf_bytes: bytes, password: str = "") -> tuple[bool, dict]:
    """Returns (ok, data). On failure, data has a 'detail' key with the
    user-facing error message SpendStory's API already writes."""
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            f"{SPENDSTORY_URL}/api/analyse",
            files={"file": ("statement.pdf", pdf_bytes, "application/pdf")},
            data={"password": password},
        )
    try:
        data = r.json()
    except Exception:
        data = {"detail": "The server returned something unexpected. Please try again."}
    return r.status_code == 200, data
