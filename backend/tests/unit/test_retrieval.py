from __future__ import annotations

from langchain_core.documents import Document

from backend.app.config import load_config
from backend.app.rag.models import (
    DocumentType,
    RetrievalFilters,
    RetrievalStatus,
    SourceType,
    sha256_text,
)
from backend.app.rag.retrieval import RetrievalService


class StubStore:
    def __init__(self, documents: list[tuple[Document, float]]) -> None:
        self.documents = documents
        self.last_filter: dict[str, str] | None = None

    def similarity_search_with_score(
        self,
        query: str,
        *,
        k: int,
        filter: dict[str, str] | None,
    ):
        self.last_query = query
        self.last_filter = filter
        return self.documents[:k]


def test_retrieval_defaults_to_public_kb_and_preserves_original_text() -> None:
    config = load_config()
    source_text = "## Route limit\n\nThe limit is 1024 routes."
    document = Document(
        page_content="embedding-only title and prefix",
        metadata={
            "chunk_id": "chunk-1",
            "article_id": "bgp-prefix-exhaustion",
            "article_title": "BGP Prefix Exhaustion",
            "source_type": "public_kb",
            "document_type": "troubleshooting",
            "source_url": "https://knowledge.catonetworks.com/docs/bgp-prefix-exhaustion",
            "section_title": "Route limit",
            "heading_path": ["Route limit"],
            "chunk_index": 0,
            "snapshot_id": "sample",
            "content_hash": sha256_text(source_text),
            "_source_text": source_text,
        },
    )
    store = StubStore([(document, 0.25)])

    result = RetrievalService(config, store).search("BGP route limit")

    assert result.status is RetrievalStatus.OK
    assert store.last_filter == {"source_type": "public_kb"}
    assert result.hits[0].text == source_text
    assert result.hits[0].citation.article_title == "BGP Prefix Exhaustion"
    assert result.hits[0].citation.section_title == "Route limit"
    assert result.hits[0].citation.chunk_id == "chunk-1"


def test_retrieval_supports_explicit_policy_and_document_type_filters() -> None:
    store = StubStore([])
    filters = RetrievalFilters(
        source_type=SourceType.INTERNAL_POLICY,
        document_type=DocumentType.POLICY,
        article_id="POL-CREDIT",
    )

    result = RetrievalService(load_config(), store).search(
        "credits require human approval",
        filters,
    )

    assert result.status is RetrievalStatus.INSUFFICIENT_EVIDENCE
    assert store.last_filter == {
        "source_type": "internal_policy",
        "document_type": "policy",
        "article_id": "POL-CREDIT",
    }


def test_retrieval_maps_database_outage_to_unavailable() -> None:
    class BrokenStore:
        def similarity_search_with_score(self, *args, **kwargs):
            del args, kwargs
            from sqlalchemy.exc import OperationalError

            raise OperationalError("query", {}, RuntimeError("database offline"))

    result = RetrievalService(load_config(), BrokenStore()).search("BGP")

    assert result.status is RetrievalStatus.UNAVAILABLE
    assert result.hits == []
    assert result.reason is not None
    assert "OperationalError" in result.reason


def test_evidence_gate_rejects_unrelated_dense_neighbors() -> None:
    unrelated = Document(
        page_content="unrelated Cato content",
        metadata={
            "chunk_id": "chunk-1",
            "article_id": "ipsec",
            "article_title": "IPsec",
            "source_type": "public_kb",
            "document_type": "troubleshooting",
            "source_url": "https://knowledge.catonetworks.com/docs/ipsec",
            "section_title": "Overview",
            "heading_path": ["Overview"],
            "chunk_index": 0,
            "snapshot_id": "sample",
            "content_hash": sha256_text("unrelated Cato content"),
            "_source_text": "unrelated Cato content",
        },
    )
    hybrid_store = StubStore([(unrelated, 1 / 61)])
    evidence_store = StubStore([(unrelated, 0.48)])

    result = RetrievalService(
        load_config(),
        hybrid_store,
        evidence_store,
    ).search("Who won the football championship?")

    assert result.status is RetrievalStatus.INSUFFICIENT_EVIDENCE
    assert result.hits == []
    assert "exceeds threshold" in str(result.reason)


def test_evidence_gate_allows_supported_nearby_content() -> None:
    supported = Document(
        page_content="embedding text",
        metadata={
            "chunk_id": "chunk-1",
            "article_id": "bgp",
            "article_title": "BGP",
            "source_type": "public_kb",
            "document_type": "troubleshooting",
            "source_url": "https://knowledge.catonetworks.com/docs/bgp",
            "section_title": "Route limits",
            "heading_path": ["Route limits"],
            "chunk_index": 0,
            "snapshot_id": "sample",
            "content_hash": sha256_text("1024 routes"),
            "_source_text": "1024 routes",
        },
    )

    result = RetrievalService(
        load_config(),
        StubStore([(supported, 1 / 61)]),
        StubStore([(supported, 0.19)]),
    ).search("How many BGP routes can a Socket accept?")

    assert result.status is RetrievalStatus.OK
    assert result.hits[0].metadata.article_id == "bgp"
