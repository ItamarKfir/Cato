from __future__ import annotations

from collections.abc import Callable

import tiktoken
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)

from backend.app.rag.models import (
    ArticleMetadata,
    ChunkMetadata,
    SourceChunk,
    chunk_id_for,
    sha256_text,
)

HEADERS = [
    ("#", "h1"),
    ("##", "h2"),
    ("###", "h3"),
]
TOKENIZER = tiktoken.get_encoding("cl100k_base")


def split_article(
    article: ArticleMetadata,
    text: str,
    *,
    chunk_size_tokens: int,
    chunk_overlap_tokens: int,
    token_counter: Callable[[str], int] | None = None,
) -> list[SourceChunk]:
    if chunk_overlap_tokens >= chunk_size_tokens:
        raise ValueError("chunk overlap must be smaller than chunk size")
    if not text.strip():
        return []
    counter = token_counter or _token_count

    sections = MarkdownHeaderTextSplitter(
        headers_to_split_on=HEADERS,
        strip_headers=False,
    ).split_text(text)
    chunks: list[SourceChunk] = []
    for section in sections:
        heading_path = tuple(
            str(section.metadata[level])
            for level in ("h1", "h2", "h3")
            if level in section.metadata
        )
        section_title = heading_path[-1] if heading_path else None
        base_metadata = _chunk_metadata(
            article,
            section_title=section_title,
            heading_path=heading_path,
            chunk_index=0,
            text=section.page_content,
        )
        available_tokens = (
            chunk_size_tokens - counter(base_metadata.embedding_prefix())
        )
        if available_tokens <= chunk_overlap_tokens:
            raise ValueError(
                f"metadata prefix leaves no token budget for article {article.article_id}"
            )
        splitter = RecursiveCharacterTextSplitter(
            separators=["\n\n", "\n", " ", ""],
            chunk_size=available_tokens,
            chunk_overlap=chunk_overlap_tokens,
            length_function=counter,
        )
        for part in splitter.split_text(section.page_content):
            metadata = _chunk_metadata(
                article,
                section_title=section_title,
                heading_path=heading_path,
                chunk_index=len(chunks),
                text=part,
            )
            chunks.append(SourceChunk(text=part, metadata=metadata))
    return chunks


def _chunk_metadata(
    article: ArticleMetadata,
    *,
    section_title: str | None,
    heading_path: tuple[str, ...],
    chunk_index: int,
    text: str,
) -> ChunkMetadata:
    return ChunkMetadata(
        chunk_id=chunk_id_for(
            article.snapshot_id,
            article.article_id,
            section_title,
            chunk_index,
            text,
        ),
        article_id=article.article_id,
        article_title=article.article_title,
        source_type=article.source_type,
        document_type=article.document_type,
        source_url=article.source_url,
        source_path=article.source_path,
        section_title=section_title,
        heading_path=heading_path,
        chunk_index=chunk_index,
        snapshot_id=article.snapshot_id,
        content_hash=sha256_text(text),
    )


def _token_count(text: str) -> int:
    return len(TOKENIZER.encode(text))
