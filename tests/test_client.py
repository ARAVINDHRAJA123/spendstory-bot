"""Smoke test against the REAL deployed SpendStory API (no bot token
needed — the client is just an HTTP call). Skipped automatically if the
service is unreachable (e.g. in CI with no network to Cloud Run)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
import httpx
from bot.client import analyse, SPENDSTORY_URL


def _service_reachable() -> bool:
    try:
        httpx.get(SPENDSTORY_URL, timeout=5).raise_for_status()  # /healthz 404s through Cloud Run edge; root always 200s
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(not _service_reachable(), reason="SpendStory service not reachable")


@pytest.mark.asyncio
async def test_analyse_rejects_non_pdf():
    ok, data = await analyse(b"not a pdf", "")
    assert ok is False
    assert "detail" in data


@pytest.mark.asyncio
async def test_analyse_rejects_corrupt_pdf():
    ok, data = await analyse(b"%PDF-1.4 garbage", "")
    assert ok is False
    assert "damaged" in data["detail"].lower() or "couldn't be read" in data["detail"].lower()
