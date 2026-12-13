# Agent Observability Decision

## Decision

Use **PostgreSQL `trace_events` as the required durable trace** and support **self-hosted Arize Phoenix as optional interactive observability**.

Phoenix is not the system of record:

- PostgreSQL traces must allow a reviewer to replay a conversation, inspect evidence, approvals, tool failures and redaction without rerunning an LLM.
- Phoenix may receive sanitized OpenTelemetry/OpenInference spans for visual debugging and evaluation.
- If Phoenix is down or not installed, the agent workflow must continue normally.

## Why PostgreSQL remains required

- Same database and deployment as the agent workflow.
- Secrets can be blocked centrally before persistence.
- Replay survives provider/model changes and does not depend on a hosted service.
- Approval decisions and ticket/action state are relational audit records.
- Works in offline deterministic tests.

## Why Phoenix is a useful optional layer

- Self-hosted and OpenTelemetry based.
- Understands LangChain/LangGraph-style agent, retriever, tool and LLM spans.
- Provides a useful UI for tracing latency, failed tool calls and multi-agent routing.
- Can be enabled without replacing the durable PostgreSQL trace.

## Safety and configuration

```yaml
observability:
  persist_postgres_trace: true
  phoenix_enabled: false
  phoenix_endpoint: http://localhost:6006/v1/traces
  project_name: cato-support-agent
```

Environment:

```text
PHOENIX_ENDPOINT=
```

Local Phoenix runs without an API key. Authentication should be added only if the observability service is exposed beyond the local machine.

Raw customer messages must be redacted before graph invocation, so Phoenix receives only sanitized values. Do not send registered admin contact details, credentials, raw approval payloads or model system prompts to observability exporters.

## Package choice

Keep Phoenix instrumentation optional. The application package exposes an `observability`
extra, while the Docker image includes it so a reviewer can enable Phoenix without rebuilding
Python dependencies. Offline tests do not require Phoenix to be enabled.

Use manual sanitized spans rather than Phoenix auto-instrumentation. Auto-instrumentors may capture prompts or provider inputs by default; the application must explicitly construct span attributes from sanitized trace-event payloads.

## Docker plan

Use one `compose.yaml` with profiles:

- `db`: PostgreSQL 16 + pgvector, required for RAG, checkpoints, tickets, approvals and traces.
- `phoenix`: optional Phoenix 18.0 self-hosted UI and OTLP collector; enabled with the `observability` profile.
- `pgadmin`: optional PostgreSQL visual inspection UI; enabled with the `database-ui` profile.
- `backend`: add later when FastAPI exists; package the Python application in a Dockerfile.
- `ui`: add later for Streamlit; keep separate from the API process.

The current phase therefore needs only `db` by default. Start optional observability with:

```bash
docker compose --profile application --profile observability up -d phoenix backend
```

Set `PHOENIX_ENABLED=1` in `.env` so backend model spans are registered and exported.

Start pgAdmin for local SQL/trace inspection with:

```bash
docker compose --profile database-ui up -d pgadmin
```

Phoenix and pgAdmin data are stored in named local volumes; they are not replacements for the PostgreSQL replay record.

No LangSmith is required. It would add another external service and is not necessary while PostgreSQL provides durable replay and Phoenix provides optional visualization.
