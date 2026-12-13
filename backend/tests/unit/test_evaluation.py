import json
from pathlib import Path

from backend.app.config import load_config
from backend.app.rag.evaluation import (
    EvaluationQuery,
    RankedDocument,
    evaluate,
    load_labeled_queries,
    load_jsonl,
)


class StaticRanker:
    def rank(self, query: str) -> list[RankedDocument]:
        if query == "best":
            return [
                RankedDocument(article_id="duplicate"),
                RankedDocument(article_id="duplicate"),
                RankedDocument(article_id="relevant"),
            ]
        return [RankedDocument(article_id="other")]


def test_evaluation_deduplicates_article_ranking() -> None:
    result = evaluate(
        StaticRanker(),
        [
            EvaluationQuery(
                question_id="q1",
                query="best",
                relevant_article_ids=["relevant"],
            )
        ],
        [1, 5],
    )

    assert result.recall_at_k == {"1": 0.0, "5": 1.0}
    assert result.mrr == 0.5


def test_fixture_evaluation_is_run_from_configuration() -> None:
    from backend.scripts.eval_retrieval import FixtureLexicalRanker

    config = load_config()
    queries = [
        EvaluationQuery.model_validate(row)
        for row in load_jsonl(config.evaluation.fixture_queries)
    ]

    summary = evaluate(
        FixtureLexicalRanker(config.evaluation.fixture_corpus),
        queries,
        config.evaluation.k_values,
    )

    assert summary.query_count == 5
    assert summary.recall_at_k["1"] == 1.0
    assert summary.recall_at_k["5"] == 1.0


def test_real_evaluation_labels_join_supplied_questions() -> None:
    config = load_config()

    queries = load_labeled_queries(
        config.evaluation.dataset,
        config.evaluation.labels,
    )

    assert len(queries) >= 10
    assert all(query.relevant_article_ids for query in queries)
    assert all(query.query for query in queries)


def test_all_labeled_articles_exist_in_selected_snapshot() -> None:
    config = load_config()
    manifest_path = (
        Path(config.sources.public_kb.root)
        / str(config.runtime.snapshot_id)
        / "manifest.json"
    )
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    article_ids = {item["article_id"] for item in manifest["articles"]}
    labels = load_jsonl(config.evaluation.labels)

    assert len(labels) == 35
    assert all(
        article_id in article_ids
        for label in labels
        for article_id in label["relevant_article_ids"]
    )


def test_evaluation_summary_declares_article_ranking_units() -> None:
    result = evaluate(
        StaticRanker(),
        [
            EvaluationQuery(
                question_id="q1",
                query="best",
                relevant_article_ids=["duplicate", "relevant"],
            )
        ],
        [1, 5],
    )

    assert result.ranking_unit == "unique_article_id"
    assert result.k_unit == "unique_article_id"

