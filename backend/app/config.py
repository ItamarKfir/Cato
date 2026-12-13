from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any
from datetime import datetime

import yaml
from pydantic import BaseModel, Field, HttpUrl, model_validator


class RuntimeConfig(BaseModel):
    snapshot_id: str | None = None


class CrawlerConfig(BaseModel):
    base_url: HttpUrl
    user_agent: str = Field(min_length=1)
    request_rate: float = Field(gt=0)
    article_limit: int = Field(default=20, gt=0)
    sample_slugs: list[str] = Field(default_factory=list)


class ChunkingConfig(BaseModel):
    size_tokens: int = Field(gt=0)
    overlap_tokens: int = Field(ge=0)
    tokenizer: str = Field(default="embedding_model", min_length=1)

    @model_validator(mode="after")
    def validate_overlap(self) -> "ChunkingConfig":
        if self.overlap_tokens >= self.size_tokens:
            raise ValueError("chunking.overlap_tokens must be smaller than size_tokens")
        return self


class EmbeddingConfig(BaseModel):
    provider: str = Field(min_length=1)
    model: str = Field(min_length=1)


class RetrievalConfig(BaseModel):
    dense_k: int = Field(gt=0)
    lexical_k: int = Field(gt=0)
    final_k: int = Field(gt=0)
    evidence_distance_threshold: float = Field(default=0.35, gt=0, lt=2)

    @model_validator(mode="after")
    def validate_final_k(self) -> "RetrievalConfig":
        if self.final_k > self.dense_k + self.lexical_k:
            raise ValueError("retrieval.final_k cannot exceed the combined candidate pool")
        return self


class ChatConfig(BaseModel):
    provider: str = "google"
    model: str = "gemini-3.5-flash-lite"
    models: dict[str, str] = Field(default_factory=dict)
    timeout_seconds: int = Field(default=30, gt=0)
    temperature: dict[str, float] = Field(default_factory=dict)


class ObservabilityConfig(BaseModel):
    persist_postgres_trace: bool = True
    phoenix_enabled: bool = False
    phoenix_endpoint: str = "http://localhost:6006/v1/traces"
    project_name: str = "cato-support-agent"


class EvaluationConfig(BaseModel):
    k_values: list[int] = Field(min_length=1)
    fixture_corpus: Path
    fixture_queries: Path
    dataset: Path
    labels: Path

    @model_validator(mode="after")
    def validate_k_values(self) -> "EvaluationConfig":
        if any(value <= 0 for value in self.k_values):
            raise ValueError("evaluation.k_values must contain positive integers")
        if len(set(self.k_values)) != len(self.k_values):
            raise ValueError("evaluation.k_values must not contain duplicates")
        return self


class PublicKBSourceConfig(BaseModel):
    source_type: str = "public_kb"
    default_document_type: str = "knowledge_article"
    language: str = Field(default="en", min_length=2)
    root: Path


class PolicyFileConfig(BaseModel):
    path: Path
    document_type: str | None = None


class InternalPolicySourceConfig(BaseModel):
    source_type: str = "internal_policy"
    default_document_type: str = "policy"
    language: str = Field(default="en", min_length=2)
    files: list[PolicyFileConfig] = Field(min_length=1)


class SourcesConfig(BaseModel):
    public_kb: PublicKBSourceConfig
    internal_policy: InternalPolicySourceConfig


class SupportDataConfig(BaseModel):
    root: Path
    demo_now: datetime
    sla_regions: dict[str, str] = Field(default_factory=dict)


class AppConfig(BaseModel):
    runtime: RuntimeConfig
    crawler: CrawlerConfig
    chunking: ChunkingConfig
    embedding: EmbeddingConfig
    retrieval: RetrievalConfig
    chat: ChatConfig
    observability: ObservabilityConfig
    evaluation: EvaluationConfig
    sources: SourcesConfig
    support_data: SupportDataConfig

    @property
    def fingerprint(self) -> str:
        canonical = json.dumps(
            self.model_dump(mode="json"),
            sort_keys=True,
            separators=(",", ":"),
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    @property
    def index_fingerprint(self) -> str:
        index_config = {
            "chunking": self.chunking.model_dump(mode="json"),
            "embedding": self.embedding.model_dump(mode="json"),
            "sources": _portable_paths(self.sources.model_dump(mode="json")),
        }
        canonical = json.dumps(
            index_config,
            sort_keys=True,
            separators=(",", ":"),
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _portable_paths(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: _portable_paths(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_portable_paths(item) for item in value]
    if isinstance(value, str):
        return value.replace("\\", "/")
    return value


def load_config(path: str | Path = "config.yaml") -> AppConfig:
    config_path = Path(path)
    with config_path.open("r", encoding="utf-8") as stream:
        raw: Any = yaml.safe_load(stream)
    if not isinstance(raw, dict):
        raise ValueError(f"{config_path} must contain a YAML object")
    config = AppConfig.model_validate(raw)
    phoenix_enabled = os.getenv("PHOENIX_ENABLED")
    if phoenix_enabled is not None:
        config = config.model_copy(
            update={
                "observability": config.observability.model_copy(
                    update={
                        "phoenix_enabled": phoenix_enabled.casefold()
                        in {"1", "true", "yes", "on"}
                    }
                )
            }
        )
    return config

