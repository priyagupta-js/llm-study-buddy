# CLAUDE.md — LLM Study Buddy

Learning project: a chat tutor that shows how an LLM request flows end to end.
**Streamlit (frontend) → FastAPI (backend) → NVIDIA-hosted LLM (OpenAI-compatible API).**

## Structure

| Path | Purpose |
|---|---|
| `frontend/app.py` | Streamlit chat UI. Keeps `messages` + `total_tokens` in `st.session_state`, POSTs `{question, history}` to `{BACKEND_URL}/chat`, shows answer + token usage |
| `frontend/.env` | `BACKEND_URL` (default `http://127.0.0.1:8000`) |
| `backend/main.py` | FastAPI app: `GET /`, `GET /health`, `POST /chat`. Validates input (Pydantic), builds messages (system prompt + last 6 history msgs + question), returns `{question, answer, model, finish_reason, usage}`. Any exception → **HTTP 502** |
| `backend/llm_service.py` | Loads `backend/.env`, creates `AsyncOpenAI` client pointed at NVIDIA, holds `SYSTEM_PROMPT`, `generate_response(messages)` returns `{answer, model, finish_reason, usage}` |
| `backend/.env` / `.env.example` | `NVIDIA_API_KEY`, `NVIDIA_BASE_URL`, `NVIDIA_MODEL`, `MAX_OUTPUT_TOKENS`, `TEMPERATURE` |
| `pyproject.toml` / `uv.lock` | uv-managed deps: fastapi, uvicorn, openai, python-dotenv, requests, streamlit (Python ≥3.12) |

## Run

```bash
uv sync
# from project root (backend is imported as a package: `backend.main`)
uv run uvicorn backend.main:app --reload --port 8000
uv run streamlit run frontend/app.py
```

Check backend: `curl http://127.0.0.1:8000/health`

## Contracts — keep in sync

- `generate_response()` return keys must cover every key `main.py` reads from `result`
  (`answer`, `model`, `finish_reason`, `usage`). A missing key raises `KeyError`, which
  `/chat` turns into a 502.
- `/chat` response must include `answer`; `usage` (optional) needs
  `input_tokens`, `output_tokens`, `total_tokens` — the frontend reads all three.
- History roles are limited to `"user" | "assistant"`; content 1–10000 chars; question 1–5000.

## Conventions / gotchas

- `.env` files are gitignored; never commit keys. Update `.env.example` when adding a variable.
- `backend/.env` is loaded by path relative to `llm_service.py`, so cwd doesn't matter.
- `NVIDIA_BASE_URL` / `NVIDIA_MODEL` have **no defaults** — if unset, the client fails at request time (→ 502).
- A 502 in the UI means "backend reached, LLM call failed". Read the backend terminal line
  `LLM request failed: <ExceptionType>: ...` for the real cause.
- Frontend sidebar hardcodes "GPT-OSS 20B"; the actual model comes from `NVIDIA_MODEL`
  (currently a Nemotron model) — the `/chat` response's `model` field is the source of truth.

## Known TODOs (from code comments)

- Replace fixed 6-message history window with a token-based context budget.
- Handle provider rate limits, timeouts, retries; structured error logging.

## Bug log

- **2026-12-09 — 502 on every `/chat`**: `main.py` read `result["finish_reason"]` but
  `llm_service.generate_response()` never returned it → `KeyError` → caught → 502. LLM call
  itself was succeeding. Fixed by returning `choice.finish_reason`.
