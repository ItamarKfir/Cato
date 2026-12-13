from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Any, Iterator

from backend.app.config import ObservabilityConfig


def configure_phoenix(config: ObservabilityConfig) -> bool:
    if not config.phoenix_enabled:
        return False
    try:
        from phoenix.otel import register
    except ImportError as error:
        raise RuntimeError(
            "Phoenix observability requires the optional arize-phoenix-otel package"
        ) from error
    endpoint = os.getenv("PHOENIX_ENDPOINT", config.phoenix_endpoint)
    register(
        project_name=config.project_name,
        endpoint=endpoint,
        auto_instrument=False,
        batch=True,
    )
    return True


@contextmanager
def model_invocation_span(
    agent_name: str,
    model: str,
    *,
    enabled: bool = False,
) -> Iterator[Any | None]:
    if not enabled:
        yield None
        return
    from opentelemetry import trace

    tracer = trace.get_tracer("cato.agent")
    with tracer.start_as_current_span(f"llm.{agent_name}") as span:
        span.set_attribute("openinference.span.kind", "LLM")
        span.set_attribute("llm.model_name", model)
        yield span

