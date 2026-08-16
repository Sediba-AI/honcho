"""Embedding pipeline: a written message should produce a stored vector.

We can't read the raw pgvector column from the REST API, but Honcho exposes
semantic search over messages. If embeddings were generated (via local Ollama
bge-m3), a semantic query should retrieve the message we wrote.
"""
import time


def test_embedding_enables_semantic_search(api, unique_ids):
    api.create_peer(unique_ids["peer"])
    api.create_session(unique_ids["session"])

    fact = "Kutollo is a community data-dividend component of Sediba AI NPC."
    api.add_messages(unique_ids["session"], [
        {"peer_id": unique_ids["peer"], "content": fact, "content_type": "text"}
    ])

    # Poll (up to ~25s) for the deriver to embed + index the message.
    # Note: the search endpoint returns a bare JSON *list*, not {"items": [...]}.
    items = []
    for _ in range(25):
        code, body = api.search_session_messages(unique_ids["session"], "community dividend structure")
        if code == 200:
            items = body if isinstance(body, list) else (body.get("items", []) if isinstance(body, dict) else [])
            if any("Kutollo" in (m.get("content") or "") for m in items):
                break
        time.sleep(1)
    assert any("Kutollo" in (m.get("content") or "") for m in items), \
        "embedding search did not surface the written fact"
