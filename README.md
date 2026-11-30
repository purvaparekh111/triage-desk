# TriageDesk — AI-assisted bug triage & resolution

An independent portfolio prototype for tracking fictional software defects. Submit an issue, receive a severity/category and investigation proposal, review the proposal, and record a resolution with an audit trail. Nothing modifies source code or runs remediation automatically.

## Quick start
```sh
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest -q
uvicorn local_app:app --reload --port 8000
```
Open http://localhost:8000 and try **Use sample**. API reference: /docs.

## Local SQLite architecture
Browser (HTML/CSS/JavaScript) → FastAPI/Pydantic → local rules or optional LLM → SQLite (issue and event tables). Parameterized SQL and conditional status updates protect data integrity. Proposed → approved → resolved, or proposed → rejected. Resolution requires approval and a substantive note. Approval is workflow state, not user identity authentication.

## Optional LLM
By default the deterministic rule engine is used, and results display the mode. To enable a model, set OPENAI_API_KEY in your local environment and optionally TRIAGE_MODEL (default gpt-4.1-mini). Never commit credentials. Issue text is sent to the configured OpenAI API when enabled; use only fictional data. Validates the returned JSON and falls back to rules on provider errors. Live provider behavior has not been verified; tests cover rules and a simulated provider failure. Suggestions are hypotheses, not verified root causes.

## Testing and deployment
Run python -m pytest -q. GitHub Actions runs the same command. Optional Docker: docker build -t triage-desk . then docker run --rm -p 127.0.0.1:8000:8000 -v triage-data:/data -e TRIAGE_DB=/data/triage.db triage-desk.

This is a single-user local demo, not a multi-tenant production service. Before hosting the SQLite application publicly add authentication, authorization, rate limits, CSRF protections where applicable, retention controls, and a durable database volume or managed database. Do not deploy SQLite to ephemeral serverless storage. No employer code, data, or documents were used. Portfolio prototype; review and understand the implementation before presenting it. MIT license.

## Hosted sandbox (v0.2)
Run `uvicorn app:app --port 8001` for the separate stateless web demo. Vercel deploys this entry point. It exposes only /api/health, /api/analyze and /api/review, never the SQLite CRUD endpoints. It does not call an LLM even when a provider key exists. Issues and review events live in localStorage (up to 50 per browser), with JSON export and clear-data controls. The backend validates the supplied state transition; the client can alter its own browser state, so this is not an authenticated workflow, tamper-proof audit log or multi-user system. Use fictional issues only. Local SQLite mode and its optional LLM integration remain available separately. The hosted and local regression suites are included in CI; live model verification remains pending.

## Source layout
- `app.py`: stateless hosted FastAPI entry point.
- `local_app.py`: local FastAPI, SQLite persistence and optional LLM adapter.
- `index.html` and `local.html`: dashboard markup for hosted and local modes.
- `frontend/`: separate CSS stylesheets and JavaScript modules (classic scripts) for each dashboard, served by FastAPI.
- `test_hosted.py` and `test_app.py`: API and asset regression tests.

Live demo: https://triage-desk-purvaparekh111-1360.vercel.app
