# Cato Support Agent Architecture

The system uses a synchronous FastAPI API and LangGraph workflow with a required durable
PostgreSQL replay record. Arize Phoenix receives sanitized OpenTelemetry spans only when it
is explicitly enabled.

## Logical architecture

```mermaid
flowchart LR
    U[Customer / reviewer browser] --> UI[Streamlit UI]
    UI --> API[FastAPI]
    API --> PRE[Redaction and precheck]
    PRE --> LG[LangGraph workflow]
    LG --> TRI[Triage agent]
    TRI --> KNOW[Knowledge agent]
    TRI --> DIAG[Diagnostics agent]
    KNOW --> RAG[Hybrid RAG]
    RAG --> VEC[(PostgreSQL pgvector)]
    DIAG --> TOOLS[Typed support tools]
    TOOLS --> DATA[Accounts / tickets / telemetry / policies]
    KNOW --> RES[Resolution agent]
    DIAG --> RES
    RES --> VALID[Action and evidence validation]
    VALID --> HITL[Human approval or safe action]
    API --> TRACE[(PostgreSQL durable trace)]
    API -. sanitized spans .-> PHX[Phoenix]
```

## Deployment architecture

```mermaid
flowchart TB
    B[Reviewer browser] --> UI[Streamlit container :8501]
    UI --> API[FastAPI container :8000]
    API --> DB[(PostgreSQL 16 + pgvector :5433)]
    API --> GEM[Google Gemini API]
    API --> EMB[FastEmbed BGE-small local model]
    API -. optional OTLP .-> PHX[Phoenix container :6006]
    B --> ADM[Optional pgAdmin :5050]
    ADM --> DB
    SEED[Committed DB seed / KB snapshot] --> DB
    VOL[(Docker volumes)] --- DB
    VOL --- PHX
```

Mermaid source files are stored in [architecture/](architecture/).

## Trust boundaries

- Customer input is redacted before graph invocation and durable tracing.
- Tool access is derived from the authenticated principal, never from model output.
- Approval payloads are validated and stored independently from the conversation.
- Cross-account actions are rejected by typed tools and backend authorization.
- PostgreSQL is the system of record for replay, approvals and support actions.
- Phoenix receives latency, token, model and cost attributes, but not prompts or customer
  messages.
