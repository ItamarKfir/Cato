from __future__ import annotations

import os

from langchain_core.embeddings import DeterministicFakeEmbedding, Embeddings
from langchain_openai import OpenAIEmbeddings
from fastembed import TextEmbedding

from backend.app.config import AppConfig, EmbeddingConfig


def create_embeddings(
    config: EmbeddingConfig,
    *,
    fake: bool = False,
) -> Embeddings:
    if fake:
        return DeterministicFakeEmbedding(size=64)
    if config.provider.lower() == "fastembed":
        return LocalFastEmbed(model=config.model)
    if config.provider.lower() == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is required for OpenAI embeddings; "
                "use --fake-embeddings only for offline integration tests"
            )
        return OpenAIEmbeddings(model=config.model, api_key=api_key)
    raise ValueError(f"Unsupported embedding provider: {config.provider}")


class LocalFastEmbed(Embeddings):
    def __init__(self, model: str) -> None:
        self._model = TextEmbedding(model_name=model)
        self.tokenizer_name = "fastembed-model-tokenizer"

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [embedding.tolist() for embedding in self._model.embed(texts)]

    def embed_query(self, text: str) -> list[float]:
        return next(iter(self._model.embed([text]))).tolist()

    def count_tokens(self, text: str) -> int:
        return self._model.token_count(text)


def effective_config(config: AppConfig, *, fake: bool) -> AppConfig:
    if not fake:
        return config
    embedding = EmbeddingConfig(
        provider="deterministic_fake",
        model="deterministic-fake-64",
    )
    return config.model_copy(update={"embedding": embedding})

