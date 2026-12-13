from __future__ import annotations

import time

from langchain_postgres import PGVectorStore
from sqlalchemy.exc import SQLAlchemyError

from backend.app.config import AppConfig
from backend.app.rag.models import (
    ChunkMetadata,
    RetrievalFilters,
    RetrievalResult,
    RetrievalStatus,
    SearchHit,
    SourceType,
)


class RetrievalService:
    def __init__(
        self,
        config: AppConfig,
        store: PGVectorStore,
        evidence_store: PGVectorStore | None = None,
    ) -> None:
        self._config = config
        self._store = store
        self._evidence_store = evidence_store

    def search(
        self,
        query: str,
        filters: RetrievalFilters | None = None,
        *,
        candidate_k: int | None = None,
    ) -> RetrievalResult:
        if candidate_k is not None and candidate_k <= 0:
            raise ValueError("candidate_k must be positive")
        if not query.strip():
            raise ValueError("query must not be blank")
        if filters is None:
            filters = RetrievalFilters(source_type=SourceType.PUBLIC_KB)
        elif filters.source_type is None:
            filters = filters.model_copy(update={"source_type": SourceType.PUBLIC_KB})
        started = time.perf_counter()
        try:
            if self._evidence_store is not None:
                evidence = self._evidence_store.similarity_search_with_score(
                    query,
                    k=1,
                    filter=_metadata_filter(filters),
                )
                if not evidence:
                    return RetrievalResult(
                        query=query,
                        status=RetrievalStatus.INSUFFICIENT_EVIDENCE,
                        config_hash=self._config.index_fingerprint,
                        latency_ms=(time.perf_counter() - started) * 1000,
                        reason="No candidates matched the retrieval filters.",
                    )
                nearest_distance = float(evidence[0][1])
                if (
                    nearest_distance
                    > self._config.retrieval.evidence_distance_threshold
                ):
                    return RetrievalResult(
                        query=query,
                        status=RetrievalStatus.INSUFFICIENT_EVIDENCE,
                        config_hash=self._config.index_fingerprint,
                        latency_ms=(time.perf_counter() - started) * 1000,
                        reason=(
                            "Nearest dense distance "
                            f"{nearest_distance:.4f} exceeds threshold "
                            f"{self._config.retrieval.evidence_distance_threshold:.4f}."
                        ),
                    )
            scored = self._store.similarity_search_with_score(
                query,
                k=candidate_k or self._config.retrieval.final_k,
                filter=_metadata_filter(filters),
            )
        except (SQLAlchemyError, OSError, RuntimeError, TimeoutError) as error:
            return RetrievalResult(
                query=query,
                status=RetrievalStatus.UNAVAILABLE,
                config_hash=self._config.index_fingerprint,
                latency_ms=(time.perf_counter() - started) * 1000,
                reason=f"{type(error).__name__}: {error}",
            )
        hits = []
        for document, score in scored:
            metadata = dict(document.metadata)
            source_text = metadata.pop("_source_text", "")
            if not source_text:
                raise ValueError(
                    f"stored chunk {metadata.get('chunk_id')} has no source text"
                )
            hits.append(
                SearchHit(
                    chunk_id=metadata["chunk_id"],
                    text=source_text,
                    metadata=ChunkMetadata.model_validate(metadata),
                    rrf_score=float(score),
                )
            )
        return RetrievalResult(
            query=query,
            status=(
                RetrievalStatus.OK
                if hits
                else RetrievalStatus.INSUFFICIENT_EVIDENCE
            ),
            hits=hits,
            config_hash=self._config.index_fingerprint,
            latency_ms=(time.perf_counter() - started) * 1000,
        )


def _metadata_filter(filters: RetrievalFilters | None) -> dict[str, str] | None:
    if filters is None:
        return None
    values = filters.model_dump(exclude_none=True, mode="json")
    return values or None

