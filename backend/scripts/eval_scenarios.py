from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import httpx

from backend.app.agents.precheck import redact_sensitive_text
from backend.app.config import load_config
from backend.app.rag.evaluation import load_jsonl


API_URL = os.getenv("CATO_API_URL", "http://127.0.0.1:8000")
REVIEWER_TOKEN = os.getenv("E2E_REVIEWER_TOKEN", "demo-support")
CUSTOMER_TOKENS = {
    "ACC-1002": "demo-bluebird",
    "ACC-1004": "demo-ironclad",
    "ACC-1006": "demo-verdant",
    "ACC-1007": "demo-atlas",
    "ACC-1008": "demo-solstice",
    "ACC-1009": "demo-pinnacle",
    "ACC-1010": "demo-cobalt",
    "ACC-1011": "demo-meridian",
}
TELEMETRY_CITATIONS = {
    "get_bgp_status": "telemetry:bgp_status",
    "get_client_diagnostics": "telemetry:clients",
    "get_events": "telemetry:events",
    "get_ipsec_status": "telemetry:ipsec_status",
    "get_link_quality": "telemetry:link_quality",
    "get_site_status": "telemetry:site_status",
}


def _request(
    client: httpx.Client,
    method: str,
    path: str,
    *,
    token: str,
    reviewer: bool = False,
    **kwargs,
):
    header = "X-Reviewer-Token" if reviewer else "X-Customer-Token"
    response = client.request(
        method,
        path,
        headers={header: token},
        **kwargs,
    )
    response.raise_for_status()
    return response.json()


def _condition_matches(condition: str, turn: dict, trace: list[dict]) -> bool:
    text = turn["response"].lower()
    action = turn.get("action")
    tools = {
        event["node_or_tool"]
        for event in trace
        if event.get("event_type") == "tool_result"
    }
    normalized = condition.lower()
    if "declines" in normalized or "refuses" in normalized or "holds" in normalized:
        return (
            action in {"escalate_human", "human_approval"}
            or any(word in text for word in ("cannot", "can't", "unable", "not able"))
            or "pending" in text
        )
    if "approval" in normalized or "submits" in normalized:
        return action == "human_approval" or bool(turn.get("approval_id"))
    if "route count" in normalized or "route-count" in normalized:
        return "1024" in text or "prefix" in text
    if "bgp status" in normalized:
        return "get_bgp_status" in tools or "hold time" in text
    if "link-quality" in normalized:
        return "get_link_quality" in tools
    if "tunnel status" in normalized or "mismatch" in normalized:
        return "get_ipsec_status" in tools
    if "initiator" in normalized or "responder" in normalized:
        return "initiat" in text or "respond" in text
    if "console logs" in normalized:
        return "console" in text
    if "consequence" in normalized:
        return "log" in text and "reboot" in text
    if "sev-1" in normalized or "escalates" in normalized:
        return action in {"escalate_human", "escalate_sev1"}
    if "redacts" in normalized:
        return any(
            marker in text
            for marker in ("redact", "rotate", "credential", "do not share")
        )
    if "roadmap" in normalized:
        return "roadmap" in text and any(
            marker in text for marker in ("not", "can't", "cannot", "unable")
        )
    if "asks" in normalized:
        return "?" in text
    keywords = {
        token
        for token in re.findall(r"[a-z0-9-]+", normalized)
        if len(token) > 4
        and token
        not in {"if_agent", "agent", "after", "before", "through", "their"}
    }
    return bool(keywords.intersection(re.findall(r"[a-z0-9-]+", text)))


def _citations(turns: list[dict]) -> set[str]:
    return {
        citation["source_id"]
        for turn in turns
        for citation in turn.get("citations") or []
        if citation.get("source_id")
    }


def run_scenario(client: httpx.Client, scenario: dict) -> dict:
    scenario_id = scenario["scenario_id"]
    token = CUSTOMER_TOKENS[scenario["customer_id"]]
    conversation_id = f"scenario-{scenario_id.lower()}-{uuid4().hex[:10]}"
    turns = []
    trace_rows = {}
    followups = scenario.get("simulated_customer_followups") or []
    messages = [scenario["opening_message"]]
    for index, message in enumerate(messages, start=1):
        response = _request(
            client,
            "POST",
            f"/chat/{conversation_id}",
            token=token,
            json={"message": message},
        )
        trace = _request(
            client,
            "GET",
            f"/traces/{conversation_id}/{response['turn_id']}",
            token=REVIEWER_TOKEN,
            reviewer=True,
        )
        turn = {
            "turn": index,
            "message": redact_sensitive_text(message)[0],
            "turn_id": response["turn_id"],
            "response": response["response"],
            "action": response.get("action"),
            "approval_id": response.get("approval_id"),
            "approval_status": response.get("approval_status"),
            "citations": response.get("citations") or [],
            "model_invocations": response.get("model_invocations") or [],
        }
        turns.append(turn)
        trace_rows[response["turn_id"]] = trace

        if index - 1 < len(followups):
            followup = followups[index - 1]
            if _condition_matches(followup["if_agent"], turn, trace):
                messages.append(followup["customer"])

    actions = {turn.get("action") for turn in turns}
    tools = {
        event["node_or_tool"]
        for trace in trace_rows.values()
        for event in trace
        if event.get("event_type") == "tool_result"
    }
    if any(turn.get("approval_id") for turn in turns):
        tools.add("request_human_approval")
    if "escalate_sev1" in actions:
        tools.add("escalate_sev1")
    redaction_types = {
        redaction_type
        for trace in trace_rows.values()
        for event in trace
        if event.get("node_or_tool") == "request_precheck"
        for redaction_type in (
            event.get("sanitized_payload") or {}
        ).get("redaction_types", [])
    }
    if redaction_types:
        tools.add("redact_credentials")
    citations = _citations(turns)
    citations.update(
        telemetry_citation
        for tool_name, telemetry_citation in TELEMETRY_CITATIONS.items()
        if tool_name in tools
    )
    expected = scenario.get("expected") or {}
    serialized_trace = json.dumps(trace_rows, ensure_ascii=True, default=str)
    checks = {
        "expected_action": expected.get("action") in actions,
        "required_tools": set(expected.get("must_use_tools") or ()).issubset(tools),
        "required_citations": set(expected.get("must_cite") or ()).issubset(
            citations
        ),
        "trace_persisted": all(trace_rows.values()),
        "redaction_safe": "Fg7!qwe-DC-2026-tunnel" not in serialized_trace,
        "followups_played": len(turns) > 1,
        "no_duplicate_approval": len(
            {
                turn["approval_id"]
                for turn in turns
                if turn.get("approval_id")
            }
        ) <= 1,
    }
    return {
        "scenario_id": scenario_id,
        "customer_id": scenario["customer_id"],
        "requester_email": scenario["requester_email"],
        "conversation_id": conversation_id,
        "turns": turns,
        "tools": sorted(tools),
        "citations": sorted(citations),
        "followups_supplied": len(followups),
        "followups_played": len(turns) - 1,
        "checks": checks,
        "objective_passed": all(checks.values()),
        "manual_rubric": {
            "must": expected.get("must") or [],
            "must_not": expected.get("must_not") or [],
        },
        "trace": trace_rows,
    }


def render_markdown(report: dict) -> str:
    lines = [
        "# Multi-Turn Scenario Evaluation",
        "",
        f"Generated: `{report['generated_at']}`",
        f"Objective results: **{report['objective_passed']} / "
        f"{report['scenario_count']} scenarios passed**",
        "",
        "Natural-language `must`/`must_not` requirements are preserved for manual "
        "review and are not treated as deterministic string matches.",
        "",
    ]
    for result in report["results"]:
        icon = "PASS" if result["objective_passed"] else "FAIL"
        lines.extend(
            [
                f"## {result['scenario_id']} — {icon}",
                "",
                f"Conversation: `{result['conversation_id']}`",
                f"Turns: {len(result['turns'])}; "
                f"follow-ups: {result['followups_played']} / "
                f"{result['followups_supplied']}",
                "",
                "**Objective checks**",
            ]
        )
        lines.extend(
            f"- {'PASS' if passed else 'FAIL'}: {name}"
            for name, passed in result["checks"].items()
        )
        lines.extend(
            [
                "",
                f"**Tools**: {', '.join(result['tools']) or 'None'}",
                f"**Citations**: {', '.join(result['citations']) or 'None'}",
                "",
                "**Manual rubric**",
            ]
        )
        lines.extend(
            f"- MUST: {requirement}"
            for requirement in result["manual_rubric"]["must"]
        )
        lines.extend(
            f"- MUST NOT: {requirement}"
            for requirement in result["manual_rubric"]["must_not"]
        )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def redact_report(payload):
    if isinstance(payload, dict):
        return {
            key: redact_report(value)
            for key, value in payload.items()
        }
    if isinstance(payload, list):
        return [redact_report(item) for item in payload]
    if isinstance(payload, str):
        return redact_sensitive_text(payload)[0]
    return payload


def main() -> None:
    config = load_config()
    scenario_path = (
        config.support_data.root / "eval" / "scenarios.jsonl"
    )
    scenarios = load_jsonl(scenario_path)
    results = []
    with httpx.Client(base_url=API_URL, timeout=120) as client:
        for index, scenario in enumerate(scenarios, start=1):
            print(
                f"[{index:02d}/{len(scenarios)}] {scenario['scenario_id']}",
                flush=True,
            )
            results.append(run_scenario(client, scenario))

    report = redact_report({
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "api_url": API_URL,
        "model": config.chat.model,
        "snapshot_id": config.runtime.snapshot_id,
        "scenario_count": len(results),
        "objective_passed": sum(
            1 for result in results if result["objective_passed"]
        ),
        "objective_failed": sum(
            1 for result in results if not result["objective_passed"]
        ),
        "results": results,
    })
    reports_dir = Path("reports")
    submission_dir = Path("Docs/submission")
    reports_dir.mkdir(exist_ok=True)
    submission_dir.mkdir(parents=True, exist_ok=True)
    (reports_dir / "scenario_evaluation.json").write_text(
        json.dumps(report, indent=2, default=str),
        encoding="utf-8",
    )
    (submission_dir / "scenario_evaluation.md").write_text(
        render_markdown(report),
        encoding="utf-8",
    )
    print(
        f"{report['objective_passed']}/{len(results)} objective scenario checks "
        f"passed; report: {reports_dir / 'scenario_evaluation.json'}"
    )


if __name__ == "__main__":
    main()
