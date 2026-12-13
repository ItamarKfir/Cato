from __future__ import annotations

import json
from pathlib import Path
from typing import Protocol, Sequence

from pydantic import BaseModel, Field


class RankedDocument(BaseModel):
    article_id: str
    score: float | None = None


class EvaluationQuery(BaseModel):
    question_id: str
    query: str
    relevant_article_ids: list[str] = Field(min_length=1)


class EvaluationLabel(BaseModel):
    question_id: str
    relevant_article_ids: list[str] = Field(min_length=1)
    section: str | None = None
    provenance: str = "manual-cato-kb-review"


class EvaluationRecord(BaseModel):
    query: EvaluationQuery
    ranked_documents: list[RankedDocument]
    latency_ms: float = Field(ge=0)


class EvaluationSummary(BaseModel):
    query_count: int
    covered_query_count: int
    recall_at_k: dict[str, float]
    mrr: float
    mean_latency_ms: float
    ranking_unit: str = "unique_article_id"
    k_unit: str = "unique_article_id"


class Ranker(Protocol):
    def rank(self, query: str) -> list[RankedDocument]: ...


def load_jsonl(path: str | Path) -> list[dict]:
    rows: list[dict] = []
    with Path(path).open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_number} must contain a JSON object")
            rows.append(value)
    return rows


def summarize(records: Sequence[EvaluationRecord], k_values: Sequence[int]) -> EvaluationSummary:
    if not records:
        raise ValueError("evaluation requires at least one record")
    if not k_values or any(value <= 0 for value in k_values):
        raise ValueError("evaluation K values must be positive")

    recalls: dict[str, list[float]] = {str(k): [] for k in k_values}
    reciprocal_ranks: list[float] = []

    for record in records:
        ranked_article_ids = _unique_article_ids(record.ranked_documents)
        relevant = set(record.query.relevant_article_ids)
        for k in k_values:
            retrieved = set(ranked_article_ids[:k])
            recalls[str(k)].append(len(relevant & retrieved) / len(relevant))

        reciprocal_rank = 0.0
        for rank, article_id in enumerate(ranked_article_ids, start=1):
            if article_id in relevant:
                reciprocal_rank = 1 / rank
                break
        reciprocal_ranks.append(reciprocal_rank)

    query_count = len(records)
    return EvaluationSummary(
        query_count=query_count,
        covered_query_count=sum(bool(record.query.relevant_article_ids) for record in records),
        recall_at_k={
            key: sum(values) / query_count for key, values in recalls.items()
        },
        mrr=sum(reciprocal_ranks) / query_count,
        mean_latency_ms=sum(record.latency_ms for record in records) / query_count,
    )


def evaluate(
    ranker: Ranker,
    queries: Sequence[EvaluationQuery],
    k_values: Sequence[int],
) -> EvaluationSummary:
    records: list[EvaluationRecord] = []
    for query in queries:
        from time import perf_counter

        started = perf_counter()
        ranked = ranker.rank(query.query)
        elapsed_ms = (perf_counter() - started) * 1000
        records.append(
            EvaluationRecord(
                query=query,
                ranked_documents=ranked,
                latency_ms=elapsed_ms,
            )
        )
    return summarize(records, k_values)


def load_labeled_queries(
    dataset_path: str | Path,
    labels_path: str | Path,
) -> list[EvaluationQuery]:
    labels = {
        label.question_id: label
        for label in (
            EvaluationLabel.model_validate(row)
            for row in load_jsonl(labels_path)
        )
    }
    questions = load_jsonl(dataset_path)
    return [
        EvaluationQuery(
            question_id=question["question_id"],
            query=question["question"],
            relevant_article_ids=labels[
                question["question_id"]
            ].relevant_article_ids,
        )
        for question in questions
        if question["question_id"] in labels
    ]


def _unique_article_ids(documents: Sequence[RankedDocument]) -> list[str]:
    seen: set[str] = set()
    article_ids: list[str] = []
    for document in documents:
        if document.article_id in seen:
            continue
        seen.add(document.article_id)
        article_ids.append(document.article_id)
    return article_ids

