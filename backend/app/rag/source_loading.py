from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from pydantic import BaseModel

from backend.app.config import AppConfig
from backend.app.rag.crawler import verify_snapshot
from backend.app.rag.models import (
    ArticleMetadata,
    DocumentType,
    SourceType,
    sha256_text,
)


class SourceDocument(BaseModel):
    article: ArticleMetadata
    text: str


def load_sources(config: AppConfig) -> list[SourceDocument]:
    snapshot_id = config.runtime.snapshot_id
    if snapshot_id is None:
        raise ValueError("runtime.snapshot_id must select an immutable snapshot")

    snapshot_root = Path(config.sources.public_kb.root) / snapshot_id
    manifest = verify_snapshot(snapshot_root)
    if manifest.failures:
        raise ValueError(
            f"snapshot {snapshot_id} contains {len(manifest.failures)} failed fetches"
        )
    documents = [
        SourceDocument(
            article=article,
            text=(snapshot_root / str(article.content_path)).read_text(
                encoding="utf-8"
            ),
        )
        for article in manifest.articles
    ]

    for policy in config.sources.internal_policy.files:
        path = Path(policy.path)
        text = path.read_text(encoding="utf-8")
        title = _markdown_title(text) or path.stem
        article_id = _policy_id(text) or path.stem
        documents.append(
            SourceDocument(
                article=ArticleMetadata(
                    article_id=article_id,
                    article_title=title,
                    source_type=SourceType.INTERNAL_POLICY,
                    document_type=DocumentType(
                        policy.document_type
                        or config.sources.internal_policy.default_document_type
                    ),
                    source_path=path.as_posix(),
                    language=config.sources.internal_policy.language,
                    snapshot_id=snapshot_id,
                    content_hash=sha256_text(text),
                ),
                text=text,
            )
        )
    return documents


def corpus_fingerprint(documents: list[SourceDocument]) -> str:
    identities = [
        document.article.model_dump(mode="json")
        for document in sorted(documents, key=lambda item: item.article.article_id)
    ]
    canonical = json.dumps(identities, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _markdown_title(text: str) -> str | None:
    match = re.search(r"^\s*#\s+(.+?)\s*$", text, flags=re.MULTILINE)
    return match.group(1) if match else None


def _policy_id(text: str) -> str | None:
    match = re.search(r"\b(POL-[A-Z0-9-]+)\b", text)
    return match.group(1) if match else None

