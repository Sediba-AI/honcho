"""Shared fixtures for the Honcho integration test suite.

Run with:  PYTHONPATH= .venv-tests/Scripts/python.exe -m pytest
By default every test is marked `live` and will SKIP (not fail) when the
Honcho stack or Ollama is unavailable, so the suite is always runnable and
reports honestly ("skipped: stack offline") instead of erroring.
"""
from __future__ import annotations

import os
import urllib.request
import urllib.error

import pytest
import requests

BASE_URL = os.environ.get("HONCHO_BASE_URL", "http://localhost:8000").rstrip("/")
WORKSPACE = os.environ.get("HONCHO_WORKSPACE", "hermes")
HEADERS = {"Content-Type": "application/json"}


def _stack_is_up() -> bool:
    try:
        r = requests.get(f"{BASE_URL}/health", timeout=3)
        return r.status_code == 200
    except requests.RequestException:
        return False


# Skip non-live runs automatically when the stack is down.
pytestmark = pytest.mark.skipif(not _stack_is_up(), reason="stack offline (localhost:8000 not healthy)")


@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL


@pytest.fixture(scope="session")
def workspace() -> str:
    return WORKSPACE


@pytest.fixture(scope="session")
def api():
    """Thin REST client bound to the live stack."""

    class Api:
        def __init__(self, base: str, ws: str):
            self.base = base
            self.ws = ws

        def _req(self, method: str, path: str, payload=None, params=None, timeout=30):
            url = f"{self.base}{path}"
            r = requests.request(
                method, url, json=payload, params=params,
                headers=HEADERS, timeout=timeout,
            )
            try:
                body = r.json() if r.content else None
            except ValueError:
                body = r.text
            return r.status_code, body

        def create_peer(self, peer_id: str, name: str | None = None):
            return self._req("POST", f"/v3/workspaces/{self.ws}/peers",
                             {"id": peer_id, "name": name or peer_id})

        def create_session(self, session_id: str):
            return self._req("POST", f"/v3/workspaces/{self.ws}/sessions",
                             {"id": session_id})

        def add_messages(self, session_id: str, messages: list[dict]):
            return self._req("POST",
                             f"/v3/workspaces/{self.ws}/sessions/{session_id}/messages",
                             {"messages": messages})

        def get_messages(self, session_id: str):
            # Honcho list endpoints are POST with an optional filters body.
            return self._req("POST",
                             f"/v3/workspaces/{self.ws}/sessions/{session_id}/messages/list",
                             {"filters": {}})

        def search_session_messages(self, session_id: str, query: str, limit: int = 5):
            return self._req("POST",
                             f"/v3/workspaces/{self.ws}/sessions/{session_id}/search",
                             {"query": query, "limit": limit})

        def search_peer(self, peer_id: str, query: str, limit: int = 5):
            return self._req("POST",
                             f"/v3/workspaces/{self.ws}/peers/{peer_id}/search",
                             {"query": query, "limit": limit})

        def peer_chat(self, peer_id: str, query: str, session_id: str | None = None):
            # Dialectic reasoning call (uses the LLM via Ollama). Slow on CPU,
            # so allow up to 240s for the agentic tool loop to finish.
            return self._req("POST", f"/v3/workspaces/{self.ws}/peers/{peer_id}/chat",
                             {"query": query, "session_id": session_id,
                              "reasoning_level": "low"}, timeout=240)

    return Api(BASE_URL, WORKSPACE)


@pytest.fixture
def unique_ids():
    """Generate collision-free ids per test run."""
    import time
    import uuid
    stamp = f"{int(time.time())}_{uuid.uuid4().hex[:8]}"
    return {
        "peer": f"test-peer-{stamp}",
        "session": f"test-session-{stamp}",
    }
