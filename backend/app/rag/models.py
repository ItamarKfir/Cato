from __future__ import annotations

import hashlib
from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, HttpUrl, model_validator


class SourceType(str, Enum):
    PUBLIC_KB = "public_kb"
    INTERNAL_POLICY = "internal_policy"


class DocumentType(str, Enum):
    KNOWLEDGE_ARTICLE = "knowledge_article"
    CONCEPTUAL = "conceptual"
    CONFIGURATION = "configuration"
    TROUBLESHOOTING = "troubleshooting"
    REFERENCE = "reference"
    POLICY = "policy"
    FAQ = "faq"
    RELEASE_NOTE = "release_note"
    UNKNOWN = "unknown"


class IndexStatus(str, Enum):
    BUILDING = "building"
    READY = "ready"
    FAILED = "failed"


class RetrievalStatus(str, Enum):
    OK = "ok"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    UNAVAILABLE = "unavailable"


class ArticleMetadata(BaseModel):
    article_id: str = Field(min_length=1)
    article_title: str = Field(min_length=1)
    source_type: SourceType
    document_type: DocumentType
    source_url: HttpUrl | None = None
    source_path: str | None = None
    language: str = Field(default="en", min_length=2)
    snapshot_id: str = Field(min_length=1)
    content_hash: str = Field(min_length=64, max_length=64)
    content_path: str | None = None
    last_updated: datetime | None = None
    crawled_at: datetime | None = None

    @model_validator(mode="after")
    def validate_locator(self) -> "ArticleMetadata":
        if self.source_type is SourceType.PUBLIC_KB and self.source_url is None:
            raise ValueError("public KB articles require source_url")
        if self.source_type is SourceType.INTERNAL_POLICY and self.source_path is None:
            raise ValueError("internal policies require source_path")
        if not (self.source_url is None) ^ (self.source_path is None):
            raise ValueError("provide exactly one of source_url or source_path")
        return self


class ChunkMetadata(BaseModel):
    chunk_id: str = Field(min_length=1)
    article_id: str = Field(min_length=1)
    article_title: str = Field(min_length=1)
    source_type: SourceType
    document_type: DocumentType
    source_url: HttpUrl | None = None
    source_path: str | None = None
    section_title: str | None = None
    heading_path: tuple[str, ...] = ()
    section_anchor: str | None = None
    chunk_index: int = Field(ge=0)
    snapshot_id: str = Field(min_length=1)
    content_hash: str = Field(min_length=64, max_length=64)

    @model_validator(mode="after")
    def validate_locator(self) -> "ChunkMetadata":
        if self.source_type is SourceType.PUBLIC_KB and self.source_url is None:
            raise ValueError("public KB chunks require source_url")
        if self.source_type is SourceType.INTERNAL_POLICY and self.source_path is None:
            raise ValueError("internal policy chunks require source_path")
        if not (self.source_url is None) ^ (self.source_path is None):
            raise ValueError("provide exactly one of source_url or source_path")
        return self

    def embedding_prefix(self) -> str:
        section = " > ".join(self.heading_path) if self.heading_path else self.section_title
        section = section or "Document"
        return (
            f"Document: {self.article_title}\n"
            f"Type: {self.document_type.value}\n"
            f"Section: {section}\n"
            "Content:\n"
        )


class SnapshotFailure(BaseModel):
    url: HttpUrl
    reason: str


class SnapshotSkip(BaseModel):
    url: HttpUrl
    reason: str


class SnapshotManifest(BaseModel):
    snapshot_id: str = Field(min_length=1)
    created_at: datetime
    source: HttpUrl
    language: str = "en"
    articles: list[ArticleMetadata]
    failures: list[SnapshotFailure] = Field(default_factory=list)
    skipped: list[SnapshotSkip] = Field(default_factory=list)
    discovered_count: int | None = None


class IndexManifest(BaseModel):
    index_version: str = Field(min_length=1)
    table_name: str = Field(min_length=1)
    snapshot_id: str = Field(min_length=1)
    config_hash: str = Field(min_length=64, max_length=64)
    corpus_hash: str = Field(min_length=64, max_length=64)
    embedding_provider: str
    embedding_model: str
    embedding_dimensions: int = Field(gt=0)
    tokenizer: str
    chunk_size_tokens: int = Field(gt=0)
    chunk_overlap_tokens: int = Field(ge=0)
    embedding_input_version: str = "title-type-heading-v1"
    article_count: int = Field(ge=0)
    chunk_count: int = Field(ge=0)
    indexed_at: datetime
    status: IndexStatus = IndexStatus.BUILDING


class SourceChunk(BaseModel):
    text: str = Field(min_length=1)
    metadata: ChunkMetadata

    @property
    def embedding_text(self) -> str:
        return f"{self.metadata.embedding_prefix()}{self.text}"


class RetrievalFilters(BaseModel):
    source_type: SourceType | None = None
    document_type: DocumentType | None = None
    article_id: str | None = None
    section_title: str | None = None
    language: str | None = None
    snapshot_id: str | None = None


class Citation(BaseModel):
    article_id: str
    article_title: str
    source_url: str | None = None
    source_path: str | None = None
    section_title: str | None = None
    chunk_id: str
    snapshot_id: str


class SearchHit(BaseModel):
    chunk_id: str
    text: str
    metadata: ChunkMetadata
    dense_rank: int | None = None
    lexical_rank: int | None = None
    rrf_score: float | None = None

    @property
    def citation(self) -> Citation:
        return Citation(
            article_id=self.metadata.article_id,
            article_title=self.metadata.article_title,
            source_url=str(self.metadata.source_url) if self.metadata.source_url else None,
            source_path=self.metadata.source_path,
            section_title=self.metadata.section_title,
            chunk_id=self.metadata.chunk_id,
            snapshot_id=self.metadata.snapshot_id,
        )


class RetrievalResult(BaseModel):
    query: str
    status: RetrievalStatus
    hits: list[SearchHit] = Field(default_factory=list)
    config_hash: str
    latency_ms: float = Field(ge=0)
    reason: str | None = None


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def chunk_id_for(
    snapshot_id: str,
    article_id: str,
    section: str | None,
    chunk_index: int,
    text: str,
) -> str:
    identity: dict[str, Any] = {
        "snapshot_id": snapshot_id,
        "article_id": article_id,
        "section": section,
        "chunk_index": chunk_index,
        "content_hash": sha256_text(text),
    }
    encoded = "\0".join(f"{key}={value}" for key, value in identity.items())
    return sha256_text(encoded)

