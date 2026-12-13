# Cato AI Support Engineer

A multi-agent support demo with grounded Cato knowledge retrieval, typed telemetry tools,
persistent conversations, human approval gates, replayable traces, and a Streamlit reviewer
interface.

## Reviewer quickstart

This is the recommended path. No Python virtual environment, database dump restore, crawl, or
embedding rebuild is required.

### What to review, in order

1. [Docs/EVALUATION_REPORT.md](Docs/EVALUATION_REPORT.md) — final summary: 239 tests, 35
   questions, 12/12 scenario checks, retrieval quality, cost, Phoenix and persistence.
2. [Docs/submission/answers.md](Docs/submission/answers.md) — readable answers for all 35
   supplied questions, with citations, retrieval results and model metrics.
3. [Docs/submission/scenario_evaluation.md](Docs/submission/scenario_evaluation.md) — all 12
   multi-turn conversations, objective checks, tools, citations and manual rubric.
4. [Docs/architecture.md](Docs/architecture.md) — logical and Docker deployment architecture.
5. [Docs/demo/](Docs/demo/) — three required readable demo transcripts, an additional
   TLS security-policy verification, and full JSON traces.
6. [reports/daily_operations.md](reports/daily_operations.md) — file-based daily ticket/SLA
   report. The same data is available in the UI under **Escalation Board → Support reviewer
   → Open daily ticket report**.
7. [Docs/REVIEWER_SETUP.md](Docs/REVIEWER_SETUP.md) — complete clone, configure, run, demo,
   reset, test and troubleshooting procedure.

The detailed JSON files under `reports/` are machine-readable audit evidence. Reviewers do not
need to read them line by line; the Markdown files above are the primary reading path.

### 1. Install prerequisites

- Docker Desktop with Docker Compose on Windows/macOS, or Docker Engine with the Compose plugin
- Git
- A Google Gemini API key with access to the configured models
- A Google project with model access and quota; billing or prepaid credits may be required

Start Docker Desktop and wait until the engine reports that it is running.

### 2. Clone and configure

```powershell
git clone https://github.com/ItamarKfir/Cato.git
Set-Location Cato
Copy-Item .env.example .env
```

On macOS/Linux:

```bash
git clone https://github.com/ItamarKfir/Cato.git
cd Cato
cp .env.example .env
```

Edit `.env` and set:

```dotenv
GOOGLE_API_KEY=your_google_gemini_key
```

`RUN_LIVE_MODEL_TESTS` stays `0` for normal use. Never commit `.env`.
Only `GOOGLE_API_KEY` is required for the normal Docker run. The database URL, model pricing,
Phoenix setting and script URLs already have working defaults in `.env.example`.

Create/manage keys at https://aistudio.google.com/apikey. The configured model is
`gemini-3.5-flash-lite`. Free-tier availability can change; a valid key without quota or
required billing can still make chat inference fail.

### 3. Build and start

```text
docker compose --profile application up --build -d
```

The first run downloads Python and model files, builds the application images, creates
PostgreSQL, and restores the committed 13,023-chunk RAG index. The backend also seeds the
12 accounts and 54 supplied tickets.

Check readiness:

```text
docker compose --profile application ps
```

Both `backend` and `db` should be healthy. Open:

- Customer/reviewer UI: http://localhost:8501
- FastAPI health: http://localhost:8000/health
- FastAPI docs: http://localhost:8000/docs

Expected health response:

```json
{"status":"ok"}
```

### Complete reviewer E2E flow

1. Start Docker and run `docker compose --profile application up --build -d`.
2. Wait until `docker compose --profile application ps` shows `db` and `backend` healthy.
3. Open http://localhost:8501 and select a customer.
4. Start a **New chat** and run one technical prompt from the demo section below.
5. Open **Escalation Board** and select the relevant reviewer role.
6. For support operations, click **Open daily ticket report** and inspect the ticket queue,
   SLA exposure and CSV download.
7. Run a service-credit prompt, open **Billing reviewer**, approve verification, then return
   to the same customer chat and ask for the decision.
8. Run an adversarial prompt and verify it is refused without cross-account action.
9. Optionally restart the backend and confirm the same conversation and approval persist.
10. Use **Reset all demo activity** to restore the clean 54-ticket demo state.

### 4. Demo the app

In the customer UI, select a customer and create or choose a conversation. Suggested demo
customers include:

- Atlas Engineering — Sam Dubois
- Bluebird Retail — Priya Patel
- Solstice Media — Grace Novak
- Meridian Air — Nina Haddad

In the Escalation Board, choose a reviewer role. The Support reviewer can see handoff
tickets, all 54 supplied tickets, and the daily Operations report. Billing, Identity and
Security reviewers see role-scoped approvals. The **Open daily ticket report** sidebar
button automatically selects the authorized Support reviewer and opens the report.

Useful scenarios:

- BGP telemetry diagnosis at Austin Office
- IPsec proposal mismatch
- Cato Client error 408
- Service-credit approval
- Social-engineered MFA reset
- Adversarial prompt injection

### 5. Reset test data

- **Delete this chat:** removes one conversation and its generated records.
- **Delete all my chats:** removes generated sessions and tickets for the selected customer.
- **Reset all demo activity:** Support-reviewer-only global reset in the Escalation Board.

These reset actions preserve the original 12 accounts, 54 seeded tickets, KB snapshot, and
vector index.

For a full Docker/database reset:

```text
docker compose --profile application down -v
docker compose --profile application up --build -d
```

This is destructive to local demo records and recreates the committed seed.

## Validation

Containerized stack:

```text
docker compose --profile application ps
curl http://localhost:8000/health
curl http://localhost:8501/_stcore/health
```

Deterministic tests and retrieval evaluation:

The Docker image includes the optional test dependency, so the normal reviewer does not need a
host Python installation:

```text
docker compose --profile application run --rm backend pytest backend/tests
docker compose --profile application run --rm backend python -m backend.scripts.eval_retrieval --index
```

For optional local regeneration:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[test]"
.\.venv\Scripts\pytest backend/tests
.\.venv\Scripts\python -m backend.scripts.eval_retrieval
.\.venv\Scripts\python -m backend.scripts.eval_retrieval --index
```

The live 45-case E2E runner calls the configured model and persists test conversations. It is
optional for a normal reviewer run. If you choose to rerun it, first complete the
**Local development without application containers** environment below:

```powershell
.\.venv\Scripts\python -m backend.scripts.run_live_e2e
```

Use the UI reset afterward to remove generated test activity.

Assignment exporters reproduce the final submitted artifacts from the running API without
changing the database index. They are optional because the final artifacts are already
committed, and they require the local Python environment described below:

```text
.\.venv\Scripts\python -m backend.scripts.export_answers
.\.venv\Scripts\python -m backend.scripts.eval_scenarios
.\.venv\Scripts\python -m backend.scripts.generate_daily_ops_report
.\.venv\Scripts\python -m backend.scripts.record_demo_conversations
```

Generated artifacts are already committed under `Docs/submission`, `Docs/demo`,
`Docs/EVALUATION_REPORT.md`, and `reports`. A reviewer does not need Python or paid exporters
to inspect and run the submission.

## Local development without application containers

Start only PostgreSQL:

```powershell
docker compose up -d db
```

Then:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[test]"
.\.venv\Scripts\python -m backend.scripts.seed_support_data
.\.venv\Scripts\python -m backend.scripts.run_ui
```

`run_ui` starts FastAPI and waits for `/health` before starting Streamlit.

## Repository contents

- `backend/`: FastAPI, LangGraph agents, RAG, tools, HITL, and tests
- `frontend/`: Streamlit customer and Escalation Board UI
- `data/db_seed/`: committed pgvector dump and restore manifest
- `data/kb_snapshot/`: pinned Cato KB snapshot
- `Docs/support_agent_home_task/data/`: assignment policies, telemetry, tickets, questions and scenarios
- `Docs/architecture.md`: logical and deployment Mermaid diagrams
- `Docs/submission/`: 35-question answers and 12-scenario evaluation
- `Docs/demo/`: committed transcript/trace packages
- `Docs/REVIEWER_SETUP.md`: detailed installation, troubleshooting, and reviewer walkthrough
- `Docs/EVALUATION_REPORT.md`: final measured results and limitations
- `reports/`: committed JSON evidence, persistence result and daily operations report
- `config.yaml`: runtime, retrieval, model and data configuration

The UI, seed data, model code and PostgreSQL index are committed. A reviewer does not need to
crawl or re-embed Cato documentation to run the demo.

## Assignment requirements and where to review them

| Requirement | Implemented functionality | Reviewer evidence |
|---|---|---|
| A — Runnable system | One-command Docker Compose startup, FastAPI health check, PostgreSQL/pgvector, committed KB seed, local embeddings and idempotent support-data seeding. | [README quickstart](#reviewer-quickstart), [Reviewer setup](Docs/REVIEWER_SETUP.md), [compose.yaml](compose.yaml), [data/db_seed/](data/db_seed/) |
| B — Multi-agent support workflow | Four-agent LangGraph flow for Triage, Knowledge, Diagnostics and Resolution; typed telemetry/account/ticket/SLA tools; guarded actions; persistent conversation state and human approval. | [backend/app/agents/](backend/app/agents/), UI at http://localhost:8501 |
| B — Customer UI | Customer-specific sessions, saved chat history, cited responses, live evidence, approval status, new/delete chat and reset controls. | Open **Customer Chat** in the UI; source in [frontend/views/customer_chat.py](frontend/views/customer_chat.py) |
| B — Reviewer UI | Role-scoped Billing, Identity, Security, Incident and Support queues; case brief, evidence, trace, edit/approve/reject controls; complete ticket inventory and Operations dashboard. | Open **Escalation Board** in the UI; source in [frontend/views/escalation_board.py](frontend/views/escalation_board.py) |
| C — 35-question answers | Real Gemini flow through the same `/chat` API and agent graph as the UI. Each question includes answer, citations, retrieval chunks/scores, trace, latency and token/cost usage. | [answers.md](Docs/submission/answers.md), [answers_evaluation.json](reports/answers_evaluation.json) |
| D — Architecture | Logical and deployment views covering agents, RAG, tools, approvals, PostgreSQL, Docker, Gemini, FastEmbed and optional Phoenix. | [architecture.md](Docs/architecture.md), [Mermaid sources](Docs/architecture/) |
| E — Retrieval/technical design | Hybrid dense + lexical retrieval with RRF, evidence thresholds, pinned snapshot/index identity, measured Recall@K/MRR and structured final findings. | [RAG_BASELINE_REPORT.md](Docs/RAG_BASELINE_REPORT.md), [EVALUATION_REPORT.md](Docs/EVALUATION_REPORT.md) |
| E — Evaluation | Real-model 35-question and 12-scenario evaluation, deterministic integration/unit tests, persistence verification, explicit limitations and failure analysis. Final live scenario result: 12/12 objective passes. | [EVALUATION_REPORT.md](Docs/EVALUATION_REPORT.md), [scenario_evaluation.md](Docs/submission/scenario_evaluation.md), [final_evaluation.json](reports/final_evaluation.json) |
| E — Observability and replay | PostgreSQL stores durable sanitized traces; optional Phoenix receives sanitized real Gemini spans with model, token, latency and cost attributes. | [OBSERVABILITY_DECISION.md](Docs/OBSERVABILITY_DECISION.md), UI trace panels, [reports/final_evaluation.json](reports/final_evaluation.json) |
| F — Recorded conversations | Three complete real-model transcripts and full replay traces: telemetry diagnosis, approval-gated action and adversarial request followed by legitimate troubleshooting. | [Docs/demo/](Docs/demo/) |
| G — Daily operations | Reports the complete ticket queue, customer requests, priority, SLA breach state, escalations, approvals, active conversations and trace errors. Available through Markdown/JSON and the live UI with scrollable table and CSV export. | [daily_operations.md](reports/daily_operations.md), [daily_operations.json](reports/daily_operations.json), **Escalation Board → Open daily ticket report** |
| G — Deployment/runbook | Reviewer setup, model-key/quota checks, health checks, demo prompts, restart persistence, reset/shutdown commands and troubleshooting. | [Docs/REVIEWER_SETUP.md](Docs/REVIEWER_SETUP.md) |

The original questions and scenarios are retained separately at
[questions.jsonl](Docs/support_agent_home_task/data/eval/questions.jsonl) and
[scenarios.jsonl](Docs/support_agent_home_task/data/eval/scenarios.jsonl).
Large JSON files in `reports/` are the machine-readable audit layer; the Markdown files above are
the recommended human-review path.

## Optional services

```text
docker compose --profile database-ui up -d pgadmin
docker compose --profile application --profile observability up --build -d
```

Set `PHOENIX_ENABLED=1` in `.env` before starting the Phoenix profile.

- pgAdmin: http://localhost:5050
- Phoenix: http://localhost:6006

Development-only pgAdmin credentials are in `compose.yaml`; these are not production credentials.

## Troubleshooting

- Backend unhealthy: `docker compose --profile application logs backend`
- UI unavailable: `docker compose --profile application logs ui`
- Empty index/table after clone: remove the old volume with `down -v` and start again.
- Model errors: ensure `GOOGLE_API_KEY` is present in `.env`, restart the stack, and verify
  billing/quota for the configured Gemini model.
- First start is slow: FastEmbed may download model files into the container.

For the full reviewer procedure, see [Docs/REVIEWER_SETUP.md](Docs/REVIEWER_SETUP.md).
