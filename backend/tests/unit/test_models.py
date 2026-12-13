import pytest
from pydantic import ValidationError

from backend.app.rag.models import (
    ChunkMetadata,
    DocumentType,
    SourceType,
    chunk_id_for,
    sha256_text,
)


def valid_chunk(**overrides: object) -> ChunkMetadata:
    fields: dict[str, object] = {
        "chunk_id": "chunk-1",
        "article_id": "article-1",
        "article_title": "BGP route limits",
        "source_type": SourceType.PUBLIC_KB,
        "document_type": DocumentType.REFERENCE,
        "source_url": "https://knowledge.catonetworks.com/docs/example",
        "section_title": "Route limit",
        "heading_path": ("BGP", "Route limit"),
        "chunk_index": 0,
        "snapshot_id": "sample-2026-12-11",
        "content_hash": sha256_text("A Socket accepts 1024 routes."),
    }
    fields.update(overrides)
    return ChunkMetadata.model_validate(fields)


def test_public_chunk_requires_url() -> None:
    with pytest.raises(ValidationError, match="source_url"):
        valid_chunk(source_url=None)


def test_chunk_locator_cannot_point_to_url_and_path() -> None:
    with pytest.raises(ValidationError, match="exactly one"):
        valid_chunk(source_path="policy.md")


def test_embedding_prefix_preserves_document_context() -> None:
    prefix = valid_chunk().embedding_prefix()

    assert "Document: BGP route limits" in prefix
    assert "Type: reference" in prefix
    assert "Section: BGP > Route limit" in prefix


def test_chunk_ids_are_deterministic() -> None:
    arguments = ("snapshot", "article", "section", 0, "content")

    assert chunk_id_for(*arguments) == chunk_id_for(*arguments)
    assert chunk_id_for(*arguments) != chunk_id_for(
        "snapshot",
        "article",
        "section",
        1,
        "content",
    )

