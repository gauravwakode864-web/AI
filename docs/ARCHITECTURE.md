# Architecture

## Components
- **Retell AI**: telephony, real-time call, voice, barge-in, recording, and transcript.
- **FastAPI**: deterministic state, extraction, eligibility decisions, Retell webhook, and dashboard API.
- **LLM**: conversational phrasing inside the production prompt. Gemini is optional only if Retell custom LLM/configuration requires it.
- **SQLite/PostgreSQL**: SQLite for local tests; PostgreSQL for concurrent production calls.
- **Dashboard**: operational status and captured fields.

## Call Flow
Retell receives customer speech and sends a transcript to the custom backend or custom LLM. The backend retains state and returns a decision and short agent response. Eligibility and handoff remain deterministic.

## Secrets
API keys remain in environment variables. `.env` is excluded from Git. Live Retell, Gemini, and webhook integrations remain pending until credentials are supplied and verified.
