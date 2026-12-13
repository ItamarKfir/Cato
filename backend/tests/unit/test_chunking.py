from backend.app.rag.chunking import split_article
from backend.app.rag.models import (
    ArticleMetadata,
    DocumentType,
    SourceType,
    sha256_text,
)


def test_split_article_preserves_title_type_and_heading_context() -> None:
    article = ArticleMetadata(
        article_id="bgp-routes",
        article_title="BGP route limits",
        source_type=SourceType.PUBLIC_KB,
        document_type=DocumentType.REFERENCE,
        source_url="https://knowledge.catonetworks.com/docs/bgp-routes",
        snapshot_id="sample",
        content_hash=sha256_text("content"),
    )
    text = "## Route Limits\n\nA Socket accepts 1024 routes from a neighbor."

    chunks = split_article(
        article,
        text,
        chunk_size_tokens=80,
        chunk_overlap_tokens=10,
    )

    assert chunks
    assert all(chunk.metadata.article_title == article.article_title for chunk in chunks)
    assert all(chunk.metadata.document_type is DocumentType.REFERENCE for chunk in chunks)
    assert all(chunk.metadata.heading_path == ("Route Limits",) for chunk in chunks)
    assert "Document: BGP route limits" in chunks[0].embedding_text
    assert "Section: Route Limits" in chunks[0].embedding_text


def test_split_article_splits_oversized_sections_and_reindexes_chunks() -> None:
    article = ArticleMetadata(
        article_id="long-guide",
        article_title="Long guide",
        source_type=SourceType.PUBLIC_KB,
        document_type=DocumentType.CONCEPTUAL,
        source_url="https://knowledge.catonetworks.com/docs/long-guide",
        snapshot_id="sample",
        content_hash=sha256_text("content"),
    )
    text = "## Steps\n\n" + "\n\n".join(
        f"Step {index} explains a distinct network operation." for index in range(30)
    )

    chunks = split_article(
        article,
        text,
        chunk_size_tokens=40,
        chunk_overlap_tokens=5,
    )

    assert len(chunks) > 1
    assert [chunk.metadata.chunk_index for chunk in chunks] == list(range(len(chunks)))
    assert len({chunk.metadata.chunk_id for chunk in chunks}) == len(chunks)


def test_chunk_budget_includes_title_type_and_heading_prefix() -> None:
    article = ArticleMetadata(
        article_id="ipsec",
        article_title="IPsec phase two failure",
        source_type=SourceType.PUBLIC_KB,
        document_type=DocumentType.TROUBLESHOOTING,
        source_url="https://knowledge.catonetworks.com/docs/ipsec",
        snapshot_id="sample",
        content_hash=sha256_text("content"),
    )

    chunks = split_article(
        article,
        "## No Proposal Chosen\n\n" + ("NO_PROPOSAL_CHOSEN " * 40),
        chunk_size_tokens=24,
        chunk_overlap_tokens=4,
        token_counter=lambda text: len(text.split()),
    )

    assert len(chunks) > 1
    assert all(
        len(f"{chunk.metadata.embedding_prefix()}{chunk.text}".split()) <= 24
        for chunk in chunks
    )
