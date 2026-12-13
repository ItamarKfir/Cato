from __future__ import annotations

import os

import psycopg

from backend.app.config import RuntimeConfig, load_config
from backend.app.rag.chunking import split_article
from backend.app.rag.embeddings import create_embeddings, effective_config
from backend.app.rag.models import RetrievalFilters, SourceType
from backend.app.rag.retrieval import RetrievalService
from backend.app.rag.source_loading import load_sources
from backend.app.rag.vector_store import (
    ingest_snapshot,
    open_evidence_store,
    open_store,
)

DEFAULT_DATABASE_URL = "postgresql://cato:cato@localhost:5433/cato_rag"


def database_url() -> str:
    return os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)


def test_pgvector_extension_persists_a_vector_round_trip() -> None:
    with psycopg.connect(database_url()) as connection:
        with connection.cursor() as cursor:
            cursor.execute("CREATE EXTENSION IF NOT EXISTS vector")
            cursor.execute("DROP TABLE IF EXISTS rag_bootstrap_probe")
            cursor.execute(
                """
                CREATE TABLE rag_bootstrap_probe (
                    id integer PRIMARY KEY,
                    metadata jsonb NOT NULL,
                    embedding vector(3) NOT NULL
                )
                """
            )
            cursor.execute(
                """
                INSERT INTO rag_bootstrap_probe (id, metadata, embedding)
                VALUES (%s, %s::jsonb, %s::vector)
                """,
                (1, '{"title":"fixture"}', "[0.1,0.2,0.3]"),
            )
            cursor.execute(
                """
                SELECT metadata->>'title', embedding <=> '[0.1,0.2,0.3]'::vector
                FROM rag_bootstrap_probe
                WHERE id = 1
                """
            )
            title, distance = cursor.fetchone()
            cursor.execute("DROP TABLE rag_bootstrap_probe")

    assert title == "fixture"
    assert distance == 0


def test_snapshot_ingestion_is_idempotent_and_searchable() -> None:
    config = load_config().model_copy(
        update={"runtime": RuntimeConfig(snapshot_id="kb-20261211T090122Z")}
    )
    config = effective_config(config, fake=True)
    embeddings = create_embeddings(config.embedding, fake=True)

    first = ingest_snapshot(config, embeddings)
    second = ingest_snapshot(config, embeddings)

    with psycopg.connect(database_url()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(f'SELECT count(*) FROM "{first.table_name}"')
            row_count = cursor.fetchone()[0]

    service = RetrievalService(
        config,
        open_store(config, embeddings, second),
    )
    result = service.search("What is the BGP route limit?")
    policy_result = service.search(
        "service credits require approval",
        RetrievalFilters(source_type=SourceType.INTERNAL_POLICY),
    )

    assert first.chunk_count == second.chunk_count
    assert row_count == first.chunk_count
    assert all(hit.metadata.source_type is SourceType.PUBLIC_KB for hit in result.hits)
    assert any(
        hit.metadata.article_id == "xops-network-playbook-bgp-prefix-exhaustion"
        for hit in result.hits
    )
    assert any(hit.metadata.article_id == "POL-CREDIT" for hit in policy_result.hits)

    exact_term = service.search("NO_PROPOSAL_CHOSEN")
    troubleshooting = service.search(
        "IPsec parameter mismatch",
        RetrievalFilters(document_type="troubleshooting"),
    )
    assert any(
        hit.metadata.article_id == "xops-network-playbook-ipsec-phase2-failure"
        for hit in exact_term.hits
    )
    assert all(
        hit.metadata.document_type.value == "troubleshooting"
        for hit in troubleshooting.hits
    )


def test_dense_and_lexical_search_work_independently() -> None:
    config = load_config().model_copy(
        update={"runtime": RuntimeConfig(snapshot_id="kb-20261211T090122Z")}
    )
    config = effective_config(config, fake=True)
    embeddings = create_embeddings(config.embedding, fake=True)
    manifest = ingest_snapshot(config, embeddings)
    documents = load_sources(config)
    source = next(
        document
        for document in documents
        if document.article.article_id
        == "xops-network-playbook-bgp-prefix-exhaustion"
    )
    target = next(
        chunk
        for chunk in split_article(
            source.article,
            source.text,
            chunk_size_tokens=config.chunking.size_tokens,
            chunk_overlap_tokens=config.chunking.overlap_tokens,
        )
        if "1024" in chunk.text
    )
    dense_store = open_evidence_store(config, embeddings, manifest)

    dense_hit = dense_store.similarity_search_with_score(
        target.embedding_text,
        k=1,
        filter={"source_type": "public_kb"},
    )[0]
    with psycopg.connect(database_url()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                f"""
                SELECT langchain_metadata->>'article_id'
                FROM "{manifest.table_name}"
                WHERE content_tsv @@ plainto_tsquery(
                    'english',
                    'NO_PROPOSAL_CHOSEN'
                )
                """
            )
            lexical_article_ids = {row[0] for row in cursor.fetchall()}

    assert dense_hit[1] < 1e-6
    assert dense_hit[0].metadata["chunk_id"] == target.metadata.chunk_id
    assert "xops-network-playbook-ipsec-phase2-failure" in lexical_article_ids

