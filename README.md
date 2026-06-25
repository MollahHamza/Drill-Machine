# QueueStorm — Ticket Sorting Service

A small web service for the **SUST CSE Carnival 2026 — Codex Mock Preliminary**.
It reads one customer-support message and returns a structured classification:
case type, severity, owning department, a two-second agent summary, a
human-review flag, and a confidence score.

- **Stack:** Python 3.12 + FastAPI
- **Classifier:** rules-based (deterministic keyword/regex rules — **no LLM, no secrets, no GPU**)
- **LLM used:** No

## Endpoints

| Method | Path          | Purpose                                          |
|--------|---------------|--------------------------------------------------|
| GET    | `/health`     | Liveness probe                                   |
| POST   | `/sort-ticket`| Classify one CRM ticket and return structured JSON |

### `POST /sort-ticket`

Request:

```json
{
  "ticket_id": "T-001",
  "channel": "app",
  "locale": "en",
  "message": "I sent 5000 taka to a wrong number this morning, please help me get it back"
}
```

Response:

```json
{
  "ticket_id": "T-001",
  "case_type": "wrong_transfer",
  "severity": "high",
  "department": "dispute_resolution",
  "agent_summary": "Customer reports sending 5000 taka to a wrong recipient and requests recovery.",
  "human_review_required": false,
  "confidence": 0.75
}
```

`ticket_id` and `message` are required; `channel` and `locale` are optional hints.
`human_review_required` is `true` for critical severity or phishing cases.

## How it works

```
app/
  main.py        # FastAPI routes (thin)
  schemas.py     # Pydantic models + enums (single source of truth)
  rules.py       # Declarative keyword rules + case_type -> {severity, department}
  classifier.py  # Pure classify() function, no I/O
  safety.py      # Summary templates + credential-request guard (§5)
```

Rules are evaluated in priority order, **safety first**: phishing signals
(OTP/PIN/password/…) are checked before anything else. Summaries are generated
from fixed templates (the raw message is never echoed), and a final guard
redacts any phrasing that would ask a customer to share a secret — so the §5
safety rule cannot be violated.

## Run locally

```bash
python -m venv .venv
# Windows PowerShell:  .venv\Scripts\Activate.ps1
# macOS/Linux:         source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Smoke test:

```bash
curl http://localhost:8000/health

curl -X POST http://localhost:8000/sort-ticket \
  -H "Content-Type: application/json" \
  -d '{"ticket_id":"T-001","message":"I sent 3000 to wrong number"}'
```

Interactive docs are served at `http://localhost:8000/docs`.

## Tests

```bash
pytest -q
```

Covers all five public sample cases, the safety guard, rule priority ordering,
and endpoint behavior.

## Run with Docker (deployment replication)

```bash
docker build -t queuestorm .
docker run -p 8000:8000 queuestorm
# -> http://localhost:8000/health
```

The image is self-contained and runs on any host (EC2, Poridhi Lab, etc.).

## Deploy to Render

1. Push this repo to GitHub (public).
2. In the Render dashboard: **New → Blueprint**, select the repo. `render.yaml`
   provisions a free web service with `/health` as the health check.
3. Render builds with `pip install -r requirements.txt` and starts with
   `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, exposing a public HTTPS URL.
4. Verify: `curl https://<your-service>.onrender.com/health`.

No secrets/env vars are required (`SERVICE_NAME` is optional cosmetic metadata).

## Configuration

| Variable       | Default      | Purpose                          |
|----------------|--------------|----------------------------------|
| `PORT`         | `8000`       | Port to bind (set by the host)   |
| `SERVICE_NAME` | `queuestorm` | Name echoed in the health probe  |

## Known issues / notes

- Classification is keyword-based; very novel phrasings may fall back to `other`.
- Bengali keyword coverage is best-effort (English is fully covered).
