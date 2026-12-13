from __future__ import annotations

import os
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from time import perf_counter
from typing import Any, Protocol, TypeVar

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel
from dotenv import load_dotenv

from backend.app.agents.observability import model_invocation_span
from backend.app.config import ChatConfig, ObservabilityConfig

OutputT = TypeVar("OutputT", bound=BaseModel)
PROMPT_ROOT = Path(__file__).with_name("prompts")
SHARED_SECURITY_PROMPT = (
    PROMPT_ROOT / "shared-security.md"
).read_text(encoding="utf-8")
load_dotenv()


def prompt_version(agent_name: str) -> str:
    agent_prompt = (PROMPT_ROOT / f"{agent_name}.md").read_text(
        encoding="utf-8"
    )
    return sha256(
        f"{SHARED_SECURITY_PROMPT}\n\n{agent_prompt}".encode("utf-8")
    ).hexdigest()[:12]


class AgentModel(Protocol):
    def structured(
        self,
        agent_name: str,
        output_type: type[OutputT],
        payload: BaseModel | dict[str, Any],
    ) -> OutputT: ...


@dataclass(frozen=True)
class ModelInvocation:
    agent_name: str
    model: str
    started_at: str
    latency_ms: float
    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None
    estimated_cost_usd: float | None = None


class ChatAgentModel:
    def __init__(
        self,
        config: ChatConfig,
        observability: ObservabilityConfig | None = None,
    ) -> None:
        self._config = config
        self._phoenix_enabled = bool(
            observability and observability.phoenix_enabled
        )
        self._invocations: ContextVar[list[ModelInvocation] | None] = ContextVar(
            "chat_agent_model_invocations",
            default=None,
        )

    def structured(
        self,
        agent_name: str,
        output_type: type[OutputT],
        payload: BaseModel | dict[str, Any],
    ) -> OutputT:
        prompt = "\n\n".join(
            (
                SHARED_SECURITY_PROMPT,
                (PROMPT_ROOT / f"{agent_name}.md").read_text(
                    encoding="utf-8"
                ),
            )
        )
        content = (
            payload.model_dump_json()
            if isinstance(payload, BaseModel)
            else json_text(payload)
        )
        model_name = self.model_name_for(agent_name)
        temperature = self._config.temperature.get(agent_name, 0)
        started_at = datetime.now(timezone.utc).isoformat()
        started = perf_counter()
        with model_invocation_span(
            agent_name,
            model_name,
            enabled=self._phoenix_enabled,
        ) as span:
            response_bundle = self._create_model(
                model_name,
                temperature,
            ).with_structured_output(
                output_type,
                include_raw=True,
            ).invoke(
                [SystemMessage(content=prompt), HumanMessage(content=content)]
            )
            elapsed_ms = (perf_counter() - started) * 1000
            parsed = response_bundle.get("parsed")
            raw = response_bundle.get("raw")
            usage = getattr(raw, "usage_metadata", None) or {}
            input_tokens = usage.get("input_tokens")
            output_tokens = usage.get("output_tokens")
            total_tokens = usage.get("total_tokens")
            estimated_cost = _estimated_cost(input_tokens, output_tokens)
            attributes = {
                "llm.token_count.prompt": input_tokens,
                "llm.token_count.completion": output_tokens,
                "llm.token_count.total": total_tokens,
                "cato.latency_ms": elapsed_ms,
                "cato.estimated_cost_usd": estimated_cost,
            }
            if span is not None:
                for key, value in attributes.items():
                    if value is not None:
                        span.set_attribute(key, value)
        invocation = ModelInvocation(
            agent_name=agent_name,
            model=model_name,
            started_at=started_at,
            latency_ms=elapsed_ms,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            estimated_cost_usd=estimated_cost,
        )
        self._record_invocation(invocation)
        response = parsed
        if response is None:
            parsing_error = response_bundle.get("parsing_error")
            raise RuntimeError(
                f"{agent_name} structured output failed: {parsing_error}"
            )
        return output_type.model_validate(response)

    def drain_invocations(self) -> list[ModelInvocation]:
        invocations = self._invocations.get()
        self._invocations.set([])
        return list(invocations or [])

    def start_invocation_capture(self) -> None:
        self._invocations.set([])

    def _record_invocation(self, invocation: ModelInvocation) -> None:
        invocations = self._invocations.get()
        if invocations is None:
            invocations = []
            self._invocations.set(invocations)
        invocations.append(invocation)

    def model_name_for(self, agent_name: str) -> str:
        return self._config.models.get(agent_name, self._config.model)

    def _create_model(self, model_name: str, temperature: float):
        provider = self._config.provider.lower()
        if provider == "google":
            from langchain_google_genai import ChatGoogleGenerativeAI

            api_key = os.getenv("GOOGLE_API_KEY")
            if not api_key:
                raise RuntimeError("GOOGLE_API_KEY is required for Google agents")
            return ChatGoogleGenerativeAI(
                model=model_name,
                google_api_key=api_key,
                timeout=self._config.timeout_seconds,
            )
        if provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise RuntimeError("OPENAI_API_KEY is required for OpenAI agents")
            return ChatOpenAI(
                model=model_name,
                api_key=api_key,
                temperature=temperature,
                timeout=self._config.timeout_seconds,
            )
        raise ValueError(f"Unsupported chat provider: {self._config.provider}")


def json_text(payload: dict[str, Any]) -> str:
    from json import dumps

    return dumps(payload, default=str, ensure_ascii=True, sort_keys=True)


def _estimated_cost(
    input_tokens: int | None,
    output_tokens: int | None,
) -> float | None:
    input_rate = os.getenv("CATO_INPUT_TOKEN_USD_PER_MILLION")
    output_rate = os.getenv("CATO_OUTPUT_TOKEN_USD_PER_MILLION")
    if not input_rate or not output_rate:
        return None
    return (
        (input_tokens or 0) * float(input_rate)
        + (output_tokens or 0) * float(output_rate)
    ) / 1_000_000

