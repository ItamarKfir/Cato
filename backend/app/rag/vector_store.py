from __future__ import annotations

import asyncio
import os
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
import psycopg
from psycopg import sql
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_postgres import PGEngine, PGVectorStore
from langchain_postgres.v2.hybrid_search_config import (
    HybridSearchConfig,
    reciprocal_rank_fusion,
)

from backend.app.config import AppConfig
from backend.app.rag.chunking import split_article
from backend.app.rag.models import (
    IndexManifest,
    IndexStatus,
    SourceChunk,
    sha256_text,
)
from backend.app.rag.source_loading import (
    SourceDocument,
    corpus_fingerprint,
    load_sources,
)

DEFAULT_DATABASE_URL = "postgresql://cato:cato@localhost:5433/cato_rag"
MANIFEST_ROOT = Path("data/index_manifests")


def ingest_snapshot(
    config: AppConfig,
    embeddings: Embeddings,
) -> IndexManifest:
    database_url = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)
    source_documents = load_sources(config)
    chunks = _build_chunks(config, source_documents, embeddings)
    dimensions = len(embeddings.embed_query("dimension probe"))
    if dimensions <= 0:
        raise ValueError("embedding provider returned an invalid empty vector")

    corpus_hash = corpus_fingerprint(source_documents)
    index_version, table_name = _index_identity(config, source_documents)
    engine = _create_engine(database_url)
    hybrid = _hybrid_config(config, table_name)
    table_is_new = not _table_exists(database_url, table_name)
    if table_is_new:
        engine.init_vectorstore_table(
            table_name=table_name,
            vector_size=dimensions,
            hybrid_search_config=hybrid,
        )
    store = PGVectorStore.create_sync(
        engine=engine,
        table_name=table_name,
        embedding_service=embeddings,
        hybrid_search_config=hybrid,
    )

    documents = [
        Document(
            page_content=chunk.embedding_text,
            metadata={
                **chunk.metadata.model_dump(mode="json"),
                "_source_text": chunk.text,
            },
        )
        for chunk in chunks
    ]
    ids = [
        str(uuid.uuid5(uuid.NAMESPACE_URL, chunk.metadata.chunk_id))
        for chunk in chunks
    ]
    _bulk_upsert_chunks(
        database_url,
        table_name,
        documents,
        ids,
        embeddings,
    )
    if table_is_new:
        store.apply_hybrid_search_index()

    manifest = IndexManifest(
        index_version=index_version,
        table_name=table_name,
        snapshot_id=str(config.runtime.snapshot_id),
        config_hash=config.index_fingerprint,
        corpus_hash=corpus_hash,
        embedding_provider=config.embedding.provider,
        embedding_model=config.embedding.model,
        embedding_dimensions=dimensions,
        tokenizer=getattr(embeddings, "tokenizer_name", "cl100k_base"),
        chunk_size_tokens=config.chunking.size_tokens,
        chunk_overlap_tokens=config.chunking.overlap_tokens,
        article_count=len(source_documents),
        chunk_count=len(chunks),
        indexed_at=datetime.now(timezone.utc),
        status=IndexStatus.READY,
    )
    MANIFEST_ROOT.mkdir(parents=True, exist_ok=True)
    (MANIFEST_ROOT / f"{index_version}.json").write_text(
        manifest.model_dump_json(indent=2),
        encoding="utf-8",
    )
    return manifest


def open_store(
    config: AppConfig,
    embeddings: Embeddings,
    manifest: IndexManifest,
) -> PGVectorStore:
    _validate_manifest(config, manifest)
    database_url = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)
    engine = _create_engine(database_url)
    return PGVectorStore.create_sync(
        engine=engine,
        table_name=manifest.table_name,
        embedding_service=embeddings,
        hybrid_search_config=_hybrid_config(config, manifest.table_name),
    )


def _bulk_upsert_chunks(
    database_url: str,
    table_name: str,
    documents: list[Document],
    ids: list[str],
    embeddings: Embeddings,
    *,
    batch_size: int = 256,
) -> None:
    psycopg_url = database_url.replace("postgresql+psycopg://", "postgresql://", 1)
    statement = sql.SQL(
        """
        INSERT INTO {} (
            langchain_id,
            content,
            embedding,
            content_tsv,
            langchain_metadata
        )
        VALUES (
            %s,
            %s,
            %s::vector,
            to_tsvector('pg_catalog.english', %s),
            %s::jsonb
        )
        ON CONFLICT (langchain_id) DO UPDATE SET
            content = EXCLUDED.content,
            embedding = EXCLUDED.embedding,
            content_tsv = EXCLUDED.content_tsv,
            langchain_metadata = EXCLUDED.langchain_metadata
        """
    ).format(sql.Identifier(table_name))

    with psycopg.connect(psycopg_url) as connection:
        with connection.cursor() as cursor:
            for start in range(0, len(documents), batch_size):
                batch = documents[start : start + batch_size]
                vectors = embeddings.embed_documents(
                    [document.page_content for document in batch]
                )
                if len(vectors) != len(batch):
                    raise ValueError("embedding provider returned the wrong batch size")
                rows = [
                    (
                        ids[start + offset],
                        document.page_content,
                        str([float(value) for value in vector]),
                        document.page_content,
                        json.dumps(
                            document.metadata,
                            ensure_ascii=True,
                            separators=(",", ":"),
                        ),
                    )
                    for offset, (document, vector) in enumerate(
                        zip(batch, vectors, strict=True)
                    )
                ]
                cursor.executemany(statement, rows)


def open_evidence_store(
    config: AppConfig,
    embeddings: Embeddings,
    manifest: IndexManifest,
) -> PGVectorStore:
    _validate_manifest(config, manifest)
    database_url = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)
    return PGVectorStore.create_sync(
        engine=_create_engine(database_url),
        table_name=manifest.table_name,
        embedding_service=embeddings,
    )


def load_index_manifest(
    config: AppConfig,
    *,
    index_version: str | None = None,
) -> IndexManifest:
    version = index_version or _index_identity(config)[0]
    path = MANIFEST_ROOT / f"{version}.json"
    if not path.exists():
        seed_path = Path("data/db_seed/index_manifest.json")
        if seed_path.exists():
            seed_manifest = IndexManifest.model_validate_json(
                seed_path.read_text(encoding="utf-8")
            )
            if seed_manifest.index_version == version:
                path = seed_path
    manifest = IndexManifest.model_validate_json(path.read_text(encoding="utf-8"))
    if manifest.config_hash != config.index_fingerprint:
        raise ValueError("index manifest is incompatible with current index configuration")
    if manifest.corpus_hash != corpus_fingerprint(load_sources(config)):
        raise ValueError("index manifest is incompatible with current corpus content")
    if manifest.status is not IndexStatus.READY:
        raise ValueError(f"index {version} is not ready")
    return manifest


def _build_chunks(
    config: AppConfig,
    documents: list[SourceDocument],
    embeddings: Embeddings,
) -> list[SourceChunk]:
    chunks: list[SourceChunk] = []
    for document in documents:
        chunks.extend(
            split_article(
                document.article,
                document.text,
                chunk_size_tokens=config.chunking.size_tokens,
                chunk_overlap_tokens=config.chunking.overlap_tokens,
                token_counter=getattr(embeddings, "count_tokens", None),
            )
        )
    if not chunks:
        raise ValueError("snapshot and policy sources produced no chunks")
    return chunks


def _hybrid_config(config: AppConfig, table_name: str) -> HybridSearchConfig:
    return HybridSearchConfig(
        tsv_column="content_tsv",
        tsv_lang="pg_catalog.english",
        fusion_function=reciprocal_rank_fusion,
        fusion_function_parameters={"rrf_k": 60},
        primary_top_k=config.retrieval.dense_k,
        secondary_top_k=config.retrieval.lexical_k,
        index_name=f"{table_name}_tsv_idx",
    )


def _index_identity(
    config: AppConfig,
    source_documents: list[SourceDocument] | None = None,
) -> tuple[str, str]:
    if config.runtime.snapshot_id is None:
        raise ValueError("runtime.snapshot_id must select an immutable snapshot")
    documents = source_documents or load_sources(config)
    short_hash = sha256_text(
        f"{config.index_fingerprint}:{corpus_fingerprint(documents)}"
    )[:16]
    return (
        f"{config.runtime.snapshot_id}-{short_hash}",
        f"cato_chunks_{short_hash}",
    )


def _validate_manifest(config: AppConfig, manifest: IndexManifest) -> None:
    if manifest.snapshot_id != config.runtime.snapshot_id:
        raise ValueError("index manifest snapshot does not match runtime configuration")
    if manifest.config_hash != config.index_fingerprint:
        raise ValueError("index manifest is incompatible with current index configuration")
    if manifest.corpus_hash != corpus_fingerprint(load_sources(config)):
        raise ValueError("index manifest is incompatible with current corpus content")


def _table_exists(database_url: str, table_name: str) -> bool:
    psycopg_url = database_url.replace("postgresql+psycopg://", "postgresql://", 1)
    with psycopg.connect(psycopg_url) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT to_regclass(%s)", (f"public.{table_name}",))
            return cursor.fetchone()[0] is not None


def _sqlalchemy_database_url(database_url: str) -> str:
    if database_url.startswith("postgresql+"):
        return database_url
    if database_url.startswith("postgresql://"):
        return database_url.replace("postgresql://", "postgresql+psycopg://", 1)
    raise ValueError("DATABASE_URL must use the PostgreSQL scheme")


def _create_engine(database_url: str) -> PGEngine:
    if os.name == "nt":
        set_policy = getattr(asyncio, "set_event_loop_policy")
        selector_policy = getattr(asyncio, "WindowsSelectorEventLoopPolicy")
        set_policy(selector_policy())
    return PGEngine.from_connection_string(url=_sqlalchemy_database_url(database_url))

