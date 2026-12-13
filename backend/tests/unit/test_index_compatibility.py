from datetime import datetime, timezone

import pytest

from backend.app.config import load_config
from backend.app.rag.models import IndexManifest, IndexStatus
from backend.app.rag.source_loading import corpus_fingerprint, load_sources
from backend.app.rag.vector_store import _index_identity, open_store


def test_incompatible_embedding_config_cannot_open_existing_index() -> None:
    config = load_config()
    manifest = IndexManifest(
        index_version="test-index",
        table_name="test-index",
        snapshot_id=str(config.runtime.snapshot_id),
        config_hash=config.index_fingerprint,
        corpus_hash=corpus_fingerprint(load_sources(config)),
        embedding_provider=config.embedding.provider,
        embedding_model=config.embedding.model,
        embedding_dimensions=384,
        tokenizer="fastembed-model-tokenizer",
        chunk_size_tokens=config.chunking.size_tokens,
        chunk_overlap_tokens=config.chunking.overlap_tokens,
        article_count=26,
        chunk_count=186,
        indexed_at=datetime.now(timezone.utc),
        status=IndexStatus.READY,
    )
    incompatible = config.model_copy(deep=True)
    incompatible.embedding.model = "different-model"

    with pytest.raises(ValueError, match="incompatible"):
        open_store(incompatible, object(), manifest)


def test_corpus_content_change_creates_a_new_index_identity() -> None:
    config = load_config()
    documents = load_sources(config)
    first = _index_identity(config, documents)
    changed = [document.model_copy(deep=True) for document in documents]
    changed[0].article.content_hash = "a" * 64

    second = _index_identity(config, changed)

    assert first != second


def test_stale_corpus_manifest_cannot_open_existing_index() -> None:
    config = load_config()
    manifest = IndexManifest(
        index_version="test-index",
        table_name="test-index",
        snapshot_id=str(config.runtime.snapshot_id),
        config_hash=config.index_fingerprint,
        corpus_hash="a" * 64,
        embedding_provider=config.embedding.provider,
        embedding_model=config.embedding.model,
        embedding_dimensions=384,
        tokenizer="fastembed-model-tokenizer",
        chunk_size_tokens=config.chunking.size_tokens,
        chunk_overlap_tokens=config.chunking.overlap_tokens,
        article_count=26,
        chunk_count=186,
        indexed_at=datetime.now(timezone.utc),
        status=IndexStatus.READY,
    )

    with pytest.raises(ValueError, match="corpus content"):
        open_store(config, object(), manifest)
