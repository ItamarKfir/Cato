from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from backend.app.config import load_config
from backend.app.config import RuntimeConfig
from backend.app.rag.evaluation import (
    EvaluationQuery,
    RankedDocument,
    evaluate,
    load_labeled_queries,
    load_jsonl,
)
from backend.app.rag.embeddings import create_embeddings, effective_config
from backend.app.rag.retrieval import RetrievalService
from backend.app.rag.vector_store import (
    load_index_manifest,
    open_evidence_store,
    open_store,
)

WORD_PATTERN = re.compile(r"[a-z0-9]+")


class FixtureLexicalRanker:
    def __init__(self, corpus_path: Path) -> None:
        self.documents = load_jsonl(corpus_path)

    def rank(self, query: str) -> list[RankedDocument]:
        query_terms = set(WORD_PATTERN.findall(query.lower()))
        ranked: list[tuple[int, str]] = []
        for document in self.documents:
            text = f"{document['title']} {document['content']}".lower()
            score = len(query_terms & set(WORD_PATTERN.findall(text)))
            ranked.append((-score, document["article_id"]))
        ranked.sort()
        return [
            RankedDocument(article_id=article_id, score=-negative_score)
            for negative_score, article_id in ranked
        ]


class IndexedRanker:
    def __init__(self, service: RetrievalService, candidate_k: int) -> None:
        self.service = service
        self.candidate_k = candidate_k

    def rank(self, query: str) -> list[RankedDocument]:
        result = self.service.search(query, candidate_k=self.candidate_k)
        chunks = [
            RankedDocument(
                article_id=hit.metadata.article_id,
                score=hit.rrf_score,
            )
            for hit in result.hits
        ]
        return [
            RankedDocument(article_id=article_id, score=score)
            for article_id, score in _unique_documents(chunks)
        ]


def _unique_documents(
    documents: list[RankedDocument],
) -> list[tuple[str, float | None]]:
    seen: set[str] = set()
    unique = []
    for document in documents:
        if document.article_id in seen:
            continue
        seen.add(document.article_id)
        unique.append((document.article_id, document.score))
    return unique


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the deterministic fixture evaluation.")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--snapshot")
    parser.add_argument(
        "--index",
        action="store_true",
        help="Evaluate the configured indexed snapshot instead of lexical fixtures.",
    )
    parser.add_argument(
        "--fake-embeddings",
        action="store_true",
        help="Run an explicitly labeled integration smoke evaluation only.",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    if args.snapshot:
        config = config.model_copy(
            update={"runtime": RuntimeConfig(snapshot_id=args.snapshot)}
        )
    config = effective_config(config, fake=args.fake_embeddings)
    if args.index:
        queries = load_labeled_queries(
            config.evaluation.dataset,
            config.evaluation.labels,
        )
        if not queries:
            raise ValueError("no labeled questions match the configured dataset")
        embeddings = create_embeddings(
            config.embedding,
            fake=args.fake_embeddings,
        )
        manifest = load_index_manifest(config)
        candidate_k = max(
            config.retrieval.final_k,
            config.retrieval.dense_k + config.retrieval.lexical_k,
        )
        snapshot_manifest = json.loads(
            (
                Path(config.sources.public_kb.root)
                / str(config.runtime.snapshot_id)
                / "manifest.json"
            ).read_text(encoding="utf-8")
        )
        indexed_article_ids = {
            article["article_id"] for article in snapshot_manifest["articles"]
        }
        missing_article_ids = {
            article_id
            for query in queries
            for article_id in query.relevant_article_ids
            if article_id not in indexed_article_ids
        }
        if missing_article_ids:
            raise ValueError(
                f"labeled article IDs are absent from the indexed snapshot: "
                f"{sorted(missing_article_ids)}"
            )
        ranker = IndexedRanker(
            RetrievalService(
                config,
                open_store(config, embeddings, manifest),
                open_evidence_store(config, embeddings, manifest),
            ),
            candidate_k,
        )
    else:
        queries = [
            EvaluationQuery.model_validate(row)
            for row in load_jsonl(config.evaluation.fixture_queries)
        ]
        ranker = FixtureLexicalRanker(config.evaluation.fixture_corpus)
    summary = evaluate(ranker, queries, config.evaluation.k_values)
    report = summary.model_dump(mode="json")
    report["config_hash"] = config.fingerprint
    report["evaluation_kind"] = (
        "index"
        if args.index and not args.fake_embeddings
        else "index_fake_embedding_smoke"
        if args.index and args.fake_embeddings
        else "deterministic_fixture"
    )
    report["candidate_unit"] = (
        "chunk" if isinstance(ranker, IndexedRanker) else "article"
    )
    report["candidate_depth"] = (
        ranker.candidate_k
        if isinstance(ranker, IndexedRanker)
        else None
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

