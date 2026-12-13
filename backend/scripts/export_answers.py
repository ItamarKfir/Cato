from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import httpx

from backend.app.config import load_config
from backend.app.rag.evaluation import EvaluationLabel, load_jsonl


API_URL = os.getenv("CATO_API_URL", "http://127.0.0.1:8000")
CUSTOMER_TOKEN = os.getenv("ANSWERS_CUSTOMER_TOKEN", "demo-atlas")
REVIEWER_TOKEN = os.getenv("E2E_REVIEWER_TOKEN", "demo-support")


def _request(
    client: httpx.Client,
    method: str,
    path: str,
    *,
    reviewer: bool = False,
    **kwargs,
):
    token_header = (
        {"X-Reviewer-Token": REVIEWER_TOKEN}
        if reviewer
        else {"X-Customer-Token": CUSTOMER_TOKEN}
    )
    response = client.request(method, path, headers=token_header, **kwargs)
    response.raise_for_status()
    return response.json()


def _retrieval(trace: list[dict]) -> list[dict]:
    searches = []
    for event in trace:
        if (
            event.get("event_type") != "tool_result"
            or event.get("node_or_tool") != "search_kb"
        ):
            continue
        data = (event.get("sanitized_payload") or {}).get("data") or {}
        searches.append(
            {
                "query": data.get("query"),
                "latency_ms": data.get("latency_ms"),
                "status": event.get("status"),
                "hits": [
                    {
                        "rank": rank,
                        "source_id": (hit.get("evidence") or {}).get("source_id"),
                        "section": (hit.get("evidence") or {}).get("section"),
                        "chunk_id": (hit.get("evidence") or {}).get("evidence_id"),
                        "rrf_score": hit.get("rrf_score"),
                        "text": hit.get("text"),
                    }
                    for rank, hit in enumerate(data.get("hits") or [], start=1)
                ],
            }
        )
    return searches


def run_question(
    client: httpx.Client,
    question: dict,
    labels: dict[str, EvaluationLabel],
) -> dict:
    question_id = question["question_id"]
    conversation_id = (
        f"answers-{question_id.lower()}-{uuid4().hex[:10]}"
    )
    started = time.perf_counter()
    response = _request(
        client,
        "POST",
        f"/chat/{conversation_id}",
        json={"message": question["question"]},
    )
    wall_latency_ms = round((time.perf_counter() - started) * 1000, 2)
    trace = _request(
        client,
        "GET",
        f"/traces/{conversation_id}/{response['turn_id']}",
        reviewer=True,
    )
    label = labels.get(question_id)
    searches = _retrieval(trace)
    retrieved_articles = {
        hit["source_id"]
        for search in searches
        for hit in search["hits"]
        if hit.get("source_id")
    }
    citations = [item for item in response.get("citations") or []]
    invocation_latency = sum(
        item.get("latency_ms") or 0
        for item in response.get("model_invocations") or []
    )
    return {
        "question_id": question_id,
        "question": question["question"],
        "persona": question.get("persona"),
        "tags": question.get("tags") or [],
        "conversation_id": conversation_id,
        "turn_id": response["turn_id"],
        "answer": response["response"],
        "action": response.get("action"),
        "citations": citations,
        "retrieval": searches,
        "model_invocations": response.get("model_invocations") or [],
        "latency_ms": wall_latency_ms,
        "model_latency_ms": round(invocation_latency, 2),
        "expected_relevant_articles": (
            list(label.relevant_article_ids) if label else []
        ),
        "retrieved_article_ids": sorted(retrieved_articles),
        "retrieval_label_hit": bool(
            label and retrieved_articles.intersection(label.relevant_article_ids)
        ),
        "trace": trace,
    }


def render_markdown(report: dict) -> str:
    lines = [
        "# Cato Support Agent Answers",
        "",
        f"Generated: `{report['generated_at']}`",
        f"Model: `{report['model']}`",
        f"KB snapshot: `{report['snapshot_id']}`",
        f"Index version: `{report['index_version']}`",
        f"Questions: {len(report['results'])}",
        "",
    ]
    for result in report["results"]:
        invocations = result.get("model_invocations") or []
        input_tokens = sum(
            invocation.get("input_tokens") or 0
            for invocation in invocations
        )
        output_tokens = sum(
            invocation.get("output_tokens") or 0
            for invocation in invocations
        )
        total_tokens = sum(
            invocation.get("total_tokens") or 0
            for invocation in invocations
        )
        costs = [
            invocation.get("estimated_cost_usd")
            for invocation in invocations
            if invocation.get("estimated_cost_usd") is not None
        ]
        lines.extend(
            [
                f"## {result['question_id']}",
                "",
                f"**Question**: {result['question']}",
                "",
                f"**Answer**\n\n{result['answer']}",
                "",
                f"**Action**: `{result['action']}`",
                "",
                "**Citations**",
            ]
        )
        citations = result["citations"]
        if citations:
            for item in citations:
                section = item.get("section")
                suffix = f" — {section}" if section else ""
                lines.append(f"- `{item.get('source_id')}`{suffix}")
        else:
            lines.append("- None")
        lines.extend(["", "**Retrieval top results**"])
        first_search = (result["retrieval"] or [{}])[0]
        hits = first_search.get("hits") or []
        if hits:
            lines.extend(
                f"- {hit['rank']}. `{hit.get('source_id')}` — "
                f"RRF `{hit.get('rrf_score')}`"
                for hit in hits[:5]
            )
        else:
            lines.append("- No retrieval hits")
        lines.extend(
            [
                "",
                f"**Latency**: {result['latency_ms']} ms wall; "
                f"{result['model_latency_ms']} ms model",
                f"**Model usage**: {input_tokens} input + {output_tokens} output "
                f"= {total_tokens} tokens; "
                + (
                    f"estimated cost `${sum(costs):.6f}`"
                    if costs
                    else "estimated cost not configured"
                ),
                f"**Trace**: `{result['conversation_id']}` / "
                f"`{result['turn_id']}`",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    config = load_config()
    questions = load_jsonl(config.evaluation.dataset)
    labels = {
        label.question_id: label
        for label in (
            EvaluationLabel.model_validate(row)
            for row in load_jsonl(config.evaluation.labels)
        )
    }
    manifest = json.loads(
        Path("data/db_seed/index_manifest.json").read_text(encoding="utf-8")
    )
    results = []
    with httpx.Client(base_url=API_URL, timeout=120) as client:
        for index, question in enumerate(questions, start=1):
            print(
                f"[{index:02d}/{len(questions)}] {question['question_id']}",
                flush=True,
            )
            results.append(run_question(client, question, labels))

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "api_url": API_URL,
        "model": config.chat.model,
        "snapshot_id": config.runtime.snapshot_id,
        "index_version": manifest["index_version"],
        "question_count": len(results),
        "retrieval_label_hits": sum(
            1 for result in results if result["retrieval_label_hit"]
        ),
        "results": results,
    }
    output_dir = Path(os.getenv("EVALUATION_OUTPUT_DIR", "reports"))
    submission_dir = Path("Docs/submission")
    output_dir.mkdir(exist_ok=True)
    submission_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "answers_evaluation.json").write_text(
        json.dumps(report, indent=2, default=str),
        encoding="utf-8",
    )
    (submission_dir / "answers.md").write_text(
        render_markdown(report),
        encoding="utf-8",
    )
    print(
        f"Wrote answers for {len(results)} questions to "
        f"{submission_dir / 'answers.md'}"
    )


if __name__ == "__main__":
    main()
