"""Memory write/read round-trip: peer -> session -> message -> readback."""
import pytest


def test_peer_creation(api, unique_ids):
    code, body = api.create_peer(unique_ids["peer"])
    assert code in (200, 201), f"create peer failed: {code} {body}"
    assert body.get("id") == unique_ids["peer"]


def test_session_creation(api, unique_ids):
    api.create_peer(unique_ids["peer"])
    code, body = api.create_session(unique_ids["session"])
    assert code in (200, 201), f"create session failed: {code} {body}"


def test_message_write_and_readback(api, unique_ids):
    api.create_peer(unique_ids["peer"])
    api.create_session(unique_ids["session"])

    content = "Founder of Sediba AI NPC; prefers self-hosted, open-source AI infra."
    code, body = api.add_messages(unique_ids["session"], [
        {"peer_id": unique_ids["peer"], "content": content, "content_type": "text"}
    ])
    assert code in (200, 201), f"message write failed: {code} {body}"

    # Read back via the list endpoint.
    code, body = api.get_messages(unique_ids["session"])
    assert code in (200, 201), f"message read failed: {code} {body}"
    items = body.get("items", []) if isinstance(body, dict) else []
    assert any(content in (m.get("content") or "") for m in items), \
        "written message not found in readback"
