import json
from pathlib import Path

import pytest

from backend.app.config import load_config
from backend.app.rag.evaluation import load_labeled_queries
from backend.scripts import run_live_e2e


def test_technical_cases_use_supplied_questions_and_reviewed_labels() -> None:
    config = load_config()
    labels = {
        item.question_id: item
        for item in load_labeled_queries(config.evaluation.dataset, config.evaluation.labels)
    }
    questions = {
        item["question_id"]: item["question"]
        for item in (
            json.loads(line)
            for line in Path(config.evaluation.dataset).read_text(encoding="utf-8").splitlines()
            if line.strip()
        )
    }
    cases = run_live_e2e.technical_question_cases()

    assert {case.case_id.removeprefix("kb-").upper() for case in cases} == questions.keys()
    assert len(cases) == len(questions)
    for case in cases:
        question_id = case.case_id.removeprefix("kb-").upper()
        assert case.message == questions[question_id]
        assert case.expected_retrieved_articles == tuple(
            labels[question_id].relevant_article_ids
        )
        assert case.expected_tools == ("search_kb",)
        for article_id in labels[question_id].relevant_article_ids:
            path = (
                Path("data") / "kb_snapshot" / str(config.runtime.snapshot_id)
                / "articles" / f"{article_id}.md"
            )
            assert path.is_file()


@pytest.mark.parametrize(
    ("case_id", "search_status", "articles", "knowledge_ran", "expected_pass"),
    [
        ("kb-q01", "ok", ("socket-mtu-and-dtls-tunnels",), True, True),
        ("kb-q01", "ok", ("unrelated-article",), True, False),
        ("kb-q01", "unavailable", ("socket-mtu-and-dtls-tunnels",), True, False),
        ("kb-q01", "ok", ("socket-mtu-and-dtls-tunnels",), False, False),
        ("kb-q28", "ok", ("xops-network-playbook-socket-offline-after-upgrade",), True, True),
        ("kb-q28", "ok", ("socket-upgrade-failure-troubleshooting",), True, True),
        ("kb-q31", "ok", ("certificate-warnings-with-blocked-https-websites",), True, True),
        ("kb-q31", "ok", ("best-practices-for-tls-inspection",), True, True),
        ("kb-q31", "ok", ("installing-the-root-certificate-for-tls-inspection",), True, True),
        ("kb-q31", "ok", ("unrelated-article",), True, False),
    ],
)
def test_technical_case_checks_actual_successful_search_hits(
    monkeypatch, case_id, search_status, articles, knowledge_ran, expected_pass
) -> None:
    class Client:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

    trace = [
        {
            "step_number": 0,
            "event_type": "tool_result",
            "node_or_tool": "search_kb",
            "status": search_status,
            "sanitized_payload": {
                "data": {"hits": [{"evidence": {"source_id": article}} for article in articles]}
            },
        }
    ]
    if knowledge_ran:
        trace.append({
            "step_number": 1,
            "event_type": "agent_output",
            "node_or_tool": "knowledge",
            "status": "ok",
            "sanitized_payload": {},
        })

    def request(client, method, path, **kwargs):
        if path.startswith("/traces/"):
            return trace
        if method == "GET":
            return [{}, {}]
        return {
            "turn_id": "turn-1",
            "response": (
                "The 10-minute grace period follows a 17 minutes upgrade period; "
                "collect console logs before rebooting."
                if case_id == "kb-q28"
                else "Answer"
            ),
            "action": "auto_resolve",
            "citations": [{"source_id": "socket-mtu-and-dtls-tunnels"}],
        }

    monkeypatch.setattr(run_live_e2e.httpx, "Client", Client)
    monkeypatch.setattr(run_live_e2e, "_request", request)
    case = next(case for case in run_live_e2e.technical_question_cases() if case.case_id == case_id)
    result = run_live_e2e.evaluate_case(case, 1)

    assert result["passed"] is expected_pass
    assert result["checks"]["search_succeeded"] is (search_status == "ok")
    assert result["checks"]["knowledge_agent_ran"] is knowledge_ran
    assert result["checks"]["required_retrieved_articles"] is (
        search_status == "ok" and bool(set(case.expected_retrieved_articles).intersection(articles))
    )
