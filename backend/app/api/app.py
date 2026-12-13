from __future__ import annotations

from contextlib import asynccontextmanager, contextmanager, AbstractContextManager
from typing import Callable

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from backend.app.agents.actions import initialize_action_schema
from backend.app.agents.checkpoint import postgres_checkpointer
from backend.app.agents.graph import (
    AgentRuntime,
    SupportConversationService,
    build_support_graph,
)
from backend.app.agents.runner import ChatAgentModel
from backend.app.agents.observability import configure_phoenix
from backend.app.agents.tools.store import initialize_support_schema, seed_support_data
from backend.app.agents.trace import TraceRecorder
from backend.app.api.routers.approvals import router as approvals_router
from backend.app.api.routers.chat import router as chat_router
from backend.app.api.routers.operations import router as operations_router
from backend.app.api.routers.tickets import router as tickets_router
from backend.app.api.routers.traces import router as traces_router
from backend.app.config import AppConfig, load_config
from backend.app.rag.embeddings import create_embeddings
from backend.app.rag.retrieval import RetrievalService
from backend.app.rag.vector_store import (
    load_index_manifest,
    open_evidence_store,
    open_store,
)
from langchain_google_genai.chat_models import ChatGoogleGenerativeAIError


@contextmanager
def build_services(config: AppConfig):
    configure_phoenix(config.observability)
    initialize_support_schema()
    initialize_action_schema()
    seed_support_data(config)
    embeddings = create_embeddings(config.embedding)
    manifest = load_index_manifest(config)
    retrieval = RetrievalService(
        config,
        open_store(config, embeddings, manifest),
        open_evidence_store(config, embeddings, manifest),
    )
    model = ChatAgentModel(config.chat, observability=config.observability)
    with postgres_checkpointer() as checkpointer:
        graph = build_support_graph(
            AgentRuntime(config, model, retrieval=retrieval),
            checkpointer=checkpointer,
        )
        yield SupportConversationService(
            graph,
            trace_recorder=TraceRecorder(),
            model=model,
        )


def create_app(
    service_context_factory: Callable[[AppConfig], AbstractContextManager] | None = None,
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        factory = service_context_factory or build_services
        app.state.service_context = factory(load_config())
        app.state.conversation_service = app.state.service_context.__enter__()
        try:
            yield
        finally:
            app.state.service_context.__exit__(None, None, None)

    app = FastAPI(
        title="Cato AI Support Engineer",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.include_router(chat_router)
    app.include_router(approvals_router)
    app.include_router(tickets_router)
    app.include_router(traces_router)
    app.include_router(operations_router)

    @app.exception_handler(PermissionError)
    async def permission_error(_request: Request, error: PermissionError):
        return JSONResponse(status_code=403, content={"detail": str(error)})

    @app.exception_handler(LookupError)
    async def lookup_error(_request: Request, error: LookupError):
        return JSONResponse(status_code=404, content={"detail": str(error)})

    @app.exception_handler(ChatGoogleGenerativeAIError)
    async def google_model_error(
        _request: Request,
        error: ChatGoogleGenerativeAIError,
    ):
        return JSONResponse(
            status_code=503,
            content={
                "detail": "Model provider is unavailable or has no billing quota",
                "error_type": "model_unavailable",
            },
        )

    @app.exception_handler(ValueError)
    async def value_error(_request: Request, error: ValueError):
        return JSONResponse(status_code=422, content={"detail": str(error)})

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()
