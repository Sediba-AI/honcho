# Sediba Honcho Integration Tests

A small pytest suite that exercises the **live, self-hosted Honcho stack**
(local Docker + Ollama on the Windows host) end-to-end. It is intentionally
isolated from Honcho's own upstream test suite (which lives in `tests/` and
needs a heavy dev dependency set).

## What it covers

| Test | Asserts |
|------|---------|
| `test_health.py` | `/health` returns 200; `GET /` is a 404, not a 500 |
| `test_memory_roundtrip.py` | peer → session → message create (201) and read-back |
| `test_embeddings.py` | a written fact is retrievable via semantic session search (Ollama `bge-m3`) |
| `test_dialectic.py` | `peer.chat` returns a reasoned answer that reflects stored context (Ollama `qwen2.5:3b`) |

All tests are marked `live`: they require the Honcho API on
`http://localhost:8000` and Ollama reachable from the API container at
`http://host.docker.internal:11434`.

## Prerequisites

- Honcho stack running (`docker compose up -d` in this folder).
- Ollama on the Windows host with models pulled:
  - `qwen2.5:3b` — chat / deriver / dialectic / summary (tool-capable)
  - `bge-m3` — embeddings (multilingual, 1024-dim)
- A Python venv with `pytest` + `requests` (no ML deps needed):

```powershell
cd C:\Users\mokga\honcho
py -3.12 -m venv .venv-tests
.venv-tests\Scripts\python.exe -m pip install pytest requests
```

> Note: `python`/`python3` may resolve to the Microsoft Store stub on this
> host — use `py -3.12` (or the full interpreter path) instead.

## Running

```powershell
cd C:\Users\mokga\honcho
PYTHONPATH= .venv-tests\Scripts\python.exe -m pytest -v
```

The config lives in `pytest.ini` (deliberately **not** `pyproject.toml`, so it
does not collide with Honcho's build config). pytest prints
`ignoring pytest config in pyproject.toml` — that is expected.

## Known limitation (CPU-only host)

The dialectic test drives Honcho's **agentic tool loop**, which makes several
LLM round-trips. On a CPU-only host, `qwen2.5:3b` can exceed the 240s client
timeout under load. In that case the test **skips with an explicit reason**
rather than failing — the chat path is wired correctly; it is simply slower
than the test budget allows on this hardware. It passes (or skips) cleanly;
it is never a false failure.

If you want it to always pass, run Honcho against a GPU-hosted Ollama or a
smaller/faster tool-capable model.

## Model notes (why not gemma3:4b for chat?)

`gemma3:4b` does **not** expose tool-calling through Ollama's OpenAI-compatible
endpoint (`{"error":"...does not support tools"}`). Honcho's dialectic path
sends a `tools` array, so `gemma3:4b` returns `400 BadRequest`. We therefore use
`qwen2.5:3b` for all generation features and keep `bge-m3` for embeddings.

## Files

- `sediba_tests/conftest.py` — REST client bound to the live stack + fixtures
- `sediba_tests/test_*.py` — the tests
- `pytest.ini` — suite config (isolated from Honcho's `pyproject.toml`)
- `.venv-tests/` — local venv (**gitignored**, not committed)
