# Aangan Capital LAP Voice Agent

> An English/Hindi voice-agent demo for qualifying Loan Against Property (LAP) enquiries.

This project combines a FastAPI backend, deterministic eligibility rules, a Retell-compatible webhook, and a live dashboard. It is designed to be easy to run locally and straightforward to review.

**Quick links:** [Get started](#quick-start) · [Features](#what-the-application-does) · [Run tests](#run-automated-tests) · [Project docs](#project-documentation)

## Quick Start

You’ll need **Git** and **Python 3.11 or 3.12**.

1. **Clone the repository**

   ```powershell
   git clone https://github.com/gauravwakode864-web/AI.git
   cd AI
   ```

2. **Create and activate a virtual environment**

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If Python 3.12 is not installed, replace `-3.12` with `-3.11`. If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again.

3. **Install dependencies**

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

4. **Start the app**

   ```powershell
   python -m uvicorn app.main:app --reload
   ```

5. **Open the dashboard**

   Visit [http://127.0.0.1:8000/dashboard](http://127.0.0.1:8000/dashboard). The API docs are at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

To stop the server, press `Ctrl+C` in the terminal. Run the tests any time with `python -m pytest -q`.

## What the Application Does

- Verifies the customer before revealing loan information.
- Captures property type, ownership, original documents, loan amount, occupation/income mode, market value, and tenure.
- Accepts answers in any order and supports corrections.
- Immediately disqualifies agricultural property, unavailable original documents, cash income, and invalid tenure.
- Routes existing-loan, EMI-reduction, refinancing, and balance-transfer requests to a specialist.
- Blocks final handoff until all required answers are valid.

The application does not promise loan approval, interest rates, or disbursement.

## Project Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Business rules](docs/BUSINESS_RULES.md)
- [Conversation flow](docs/CONVERSATION_FLOW.md)
- [System prompt](docs/SYSTEM_PROMPT.md)
- [Test cases](docs/TEST_CASES.md)
- [Planned improvements](docs/IMPROVEMENTS.md)

## Technology

- Python 3.11 or 3.12
- FastAPI
- Pydantic
- Uvicorn
- pytest
- HTML and JavaScript dashboard
- Retell AI-compatible webhook integration

A Retell account and API credentials are optional for local testing. No live call, recording, or external AI integration is assumed.

## Project Structure

```text
app/
  main.py       FastAPI routes and conversation responses
  models.py     API request models
  state.py      State machine, parsing, and eligibility rules
config/
  retell_agent.example.json
static/
  dashboard.html
tests/
  test_state.py
  test_scenarios.py
docs/
  SYSTEM_PROMPT.md
  CONVERSATION_FLOW.md
  BUSINESS_RULES.md
  ARCHITECTURE.md
  TEST_CASES.md
  IMPROVEMENTS.md
.env.example
.gitignore
requirements.txt
```

The quick start uses Windows and PowerShell. On other operating systems, use the equivalent virtual-environment activation command for your shell. No database is required for local development; conversation data is kept in memory.

## Configuration

No environment variable is required for local execution.

For Retell or Gemini integration, copy the example file:

```powershell
Copy-Item .env.example .env
```

Then edit `.env`:

```text
RETELL_API_KEY=
RETELL_AGENT_ID=
RETELL_WEBHOOK_SECRET=
GEMINI_API_KEY=
COMPANY_NAME=Aangan Capital
AGENT_NAME=Aarav
AGENT_GENDER=Male
LANGUAGE_TO_SPEAK=English
PUBLIC_BASE_URL=http://localhost:8000
```

Never commit `.env` or place API keys in source code. `.env` is excluded through `.gitignore`.

## Run the Application

With the virtual environment active:

```powershell
python -m uvicorn app.main:app --reload
```

The server normally starts at `http://127.0.0.1:8000`.

Open:

- Dashboard: http://127.0.0.1:8000/dashboard
- Swagger API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

Keep the terminal running while using the application. Stop it with `Ctrl+C`.

## Run Automated Tests

Run the complete local suite:

```powershell
python -m pytest -q
```

The suite contains state-machine and API scenarios covering:

- Eligible customer
- Agricultural property
- Cash income
- Missing original documents
- Loan amount above ₹75 lakh
- Existing-loan transfer
- Out-of-order answers
- Corrections
- Interruptions
- Unclear responses
- Hindi and mixed-language input
- Callback requests
- Wrong-person calls
- Human-agent requests
- Speech-to-text errors

The tests are scripted local validations. They are not live phone calls or proof of a Retell integration.

## Use the API

### 1. Create a conversation

```powershell
curl.exe -X POST http://127.0.0.1:8000/conversations `
  -H "Content-Type: application/json" `
  -d '{"customer_name":"Ramesh","language":"English"}'
```

Copy `conversation_id` from the response.

### 2. Submit collected answers

```powershell
curl.exe -X POST http://127.0.0.1:8000/conversations/CONVERSATION_ID/answers `
  -H "Content-Type: application/json" `
  -d '{"property_type":"Residential","ownership":"Sole ownership","documents":"Available","loan_amount":4000000,"occupation_income":"Salaried; bank received income","market_value":10000000,"tenure":10}'
```

Replace `CONVERSATION_ID` with the ID returned during creation.

### 3. Process customer speech

```powershell
curl.exe -X POST http://127.0.0.1:8000/conversations/CONVERSATION_ID/utterance `
  -H "Content-Type: application/json" `
  -d '{"utterance":"I have a residential house and the original documents are ready"}'
```

The response includes:

- Current stage
- Collected answers
- Missing fields
- Eligibility status
- Disqualification reason
- Transfer detection
- Final handoff permission
- Suggested agent response

The browser dashboard refreshes conversation records from `/api/conversations` every three seconds.

## Retell Setup

1. Create or sign in to a Retell AI account.
2. Create an agent and choose a professional Indian English/Hindi-compatible voice.
3. Open `docs/SYSTEM_PROMPT.md` and paste its contents into the Retell agent instructions field.
4. Set the agent language and variables according to the deployed campaign data.
5. Configure the webhook URL as:

```text
PUBLIC_BASE_URL/retell/webhook
```

For local Retell testing, expose port 8000 through an HTTPS tunnel, for example a tunnel supported by the Retell account or your deployment environment. Set `PUBLIC_BASE_URL` to that public HTTPS URL.

The current webhook endpoint acknowledges Retell events but does not yet make authenticated outbound calls. Live telephony requires:

- A verified Retell account and agent
- Retell API credentials
- A funded or trial calling account where required
- A public HTTPS backend
- A tested customer phone number
- Authorization to place the call

Do not configure or run live calls until those items are available and approved.

## Voice Platform Configuration

Use `config/retell_agent.example.json` as configuration guidance, not as a verified Retell account export.

The prompt defines the conversational logic, while [app/state.py](app/state.py) contains the authoritative eligibility rules. The voice platform should extract the customer's latest information but must call or implement the backend rules before permitting a handoff.

## Troubleshooting

### Port 8000 is already in use

Start on another port:

```powershell
python -m uvicorn app.main:app --reload --port 8001
```

Then use port 8001 in the URLs.

### PowerShell does not recognize `pytest` or `uvicorn`

Activate `.venv` and retry:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Use `python -m pytest` instead of `pytest` if needed.

### Python module or dependency error

Run from the project root and verify the environment:

```powershell
python --version
python -m pip install -r requirements.txt
python -m compileall app
```

### Dashboard shows no conversations

Start or create a conversation through `/docs` or the `/conversations` API. The dashboard only displays conversations stored in the running backend process.

Conversation state is memory-only. Restarting the server clears local conversations. Production use requires a PostgreSQL or equivalent persistent database.

## Submission Evidence

This repository contains no fake call recordings or public transcript URLs.

Before assignment submission:

1. Run the automated tests.
2. Configure a real voice agent in Retell or another approved platform.
3. Perform English and Hindi test calls.
4. Download or publish the call recording and transcript.
5. Set public sharing to "Anyone with the link" where permitted.
6. Update [docs/TEST_CASES.md](docs/TEST_CASES.md) and [docs/IMPROVEMENTS.md](docs/IMPROVEMENTS.md) with only verified evidence.
7. Submit through https://forms.gle/mCAarVeUehsbUYDp8.

Do not submit the form automatically.