from datetime import datetime, timezone

from backend.app.operations import _sla_state, render_operations_markdown
from backend.app.config import load_config
from backend.app.agents.precheck import redact_sensitive_text
from backend.scripts.eval_scenarios import _condition_matches
from backend.scripts.export_answers import render_markdown
from backend.scripts.apply_model_pricing import apply_pricing


def test_scenario_condition_supports_action_and_tool_branches() -> None:
    turn = {
        "response": (
            "The tunnel has a parameter mismatch. Cato initiates; can you confirm?"
        ),
        "action": "auto_resolve",
    }
    trace = [
        {
            "event_type": "tool_result",
            "node_or_tool": "get_ipsec_status",
        }
    ]

    assert _condition_matches("reads tunnel status and explains the mismatch", turn, trace)
    assert _condition_matches("asks whether Cato is initiator / responder", turn, trace)


def test_psk_redaction_consumes_colon_before_secret() -> None:
    sanitized, types, count = redact_sensitive_text(
        "PSK on our side is: Fg7!qwe-DC-2026-tunnel. Confirm?"
    )

    assert "Fg7!qwe" not in sanitized
    assert sanitized == "PSK on our side is: [REDACTED] Confirm?"
    assert types == ("psk",)
    assert count == 1


def test_answers_markdown_contains_source_and_metrics() -> None:
    report = {
        "generated_at": "2026-12-12T00:00:00Z",
        "model": "test-model",
        "snapshot_id": "snapshot",
        "index_version": "index",
        "results": [
            {
                "question_id": "Q01",
                "question": "Question?",
                "answer": "Answer.",
                "action": "auto_resolve",
                "citations": [{"source_id": "article", "section": "MTU"}],
                "retrieval": [
                    {
                        "hits": [
                            {
                                "rank": 1,
                                "source_id": "article",
                                "rrf_score": 0.03,
                            }
                        ]
                    }
                ],
                "latency_ms": 12,
                "model_latency_ms": 8,
                "conversation_id": "conversation",
                "turn_id": "turn",
            }
        ],
    }

    rendered = render_markdown(report)

    assert "## Q01" in rendered
    assert "`article` — MTU" in rendered
    assert "12 ms wall; 8 ms model" in rendered


def test_model_pricing_uses_recorded_provider_tokens() -> None:
    report = {
        "model": "gemini-3.5-flash-lite",
        "results": [{
            "model_invocations": [{
                "agent_name": "triage",
                "input_tokens": 1_000,
                "output_tokens": 100,
                "estimated_cost_usd": None,
            }]
        }],
    }

    priced = apply_pricing(report, 0.30, 2.50)
    invocation = priced["results"][0]["model_invocations"][0]

    assert invocation["estimated_cost_usd"] == 0.00055
    assert priced["pricing"]["source"].startswith("https://aistudio.google.com/")


def test_operations_report_marks_breached_sla_and_renders() -> None:
    state = _sla_state(
        {
            "ticket_id": "TCK-1",
            "customer_id": "ACC-1001",
            "priority": "P1",
            "tier": "Standard",
            "product_area": "connectivity",
            "created_at": datetime(2026, 1, 1, tzinfo=timezone.utc),
        },
        datetime(2026, 1, 2, tzinfo=timezone.utc),
        load_config(),
    )
    report = {
        "generated_at": "2026-01-02T00:00:00+00:00",
        "clock": "test clock",
        "summary": {
            "generated_tickets": 1,
            "total_tickets": 1,
            "open_tickets": 1,
            "escalations": 1,
            "pending_approvals": 0,
            "active_conversations": 0,
            "trace_errors": 0,
            "first_response_breaches": 1,
            "resolution_breaches": 1,
        },
        "tickets_by_priority": {"P1": 1},
        "ticket_queue": [],
        "limitations": ["SLA is evaluated with the configured demo clock."],
        "pending_approvals": [],
        "sla_state": [state],
    }

    assert state["priority"] == "P1"
    assert state["first_response_state"] == "breached"
    assert "TCK-1" in render_operations_markdown(report)
