from __future__ import annotations

import csv
import json
from pathlib import Path

from backend.app.config import load_config
from backend.app.rag.evaluation import load_jsonl

ROOT = Path("Docs/support_agent_home_task/data")


def test_assignment_bundle_has_required_record_counts() -> None:
    with (ROOT / "tickets" / "accounts.csv").open(
        "r", encoding="utf-8", newline=""
    ) as stream:
        accounts = list(csv.DictReader(stream))
    tickets = load_jsonl(ROOT / "tickets" / "tickets.jsonl")
    questions = load_jsonl(ROOT / "eval" / "questions.jsonl")
    scenarios = load_jsonl(ROOT / "eval" / "scenarios.jsonl")
    sites = json.loads(
        (ROOT / "telemetry" / "sites.json").read_text(encoding="utf-8")
    )["sites"]

    assert len(accounts) == 12
    assert len(tickets) == 54
    assert sum(ticket["status"] == "open" for ticket in tickets) == 52
    assert sum(ticket["status"] == "closed" for ticket in tickets) == 2
    assert len(sites) == 25
    assert len(questions) == 35
    assert len(scenarios) == 12


def test_every_policy_and_telemetry_source_family_is_present() -> None:
    policies = sorted((ROOT / "policies").glob("POL-*.md"))
    telemetry = ROOT / "telemetry"

    assert [path.name for path in policies] == [
        "POL-CRED.md",
        "POL-CREDIT.md",
        "POL-IDV.md",
        "POL-SEC.md",
        "POL-SEV1.md",
    ]
    assert (ROOT / "sla_policy.md").is_file()
    assert (telemetry / "sites.json").is_file()
    assert len(list((telemetry / "events").glob("*.jsonl"))) == 25
    assert len(list((telemetry / "link_quality").glob("*.csv"))) == 25
    assert len(list((telemetry / "bgp_status").glob("*.json"))) >= 1
    assert len(list((telemetry / "ipsec_status").glob("*.json"))) >= 1
    assert len(list((telemetry / "clients").glob("*.json"))) >= 1


def test_runtime_uses_full_committed_kb_snapshot_and_frozen_time() -> None:
    config = load_config()
    manifest_path = (
        Path(config.sources.public_kb.root)
        / str(config.runtime.snapshot_id)
        / "manifest.json"
    )
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert manifest["snapshot_id"] == config.runtime.snapshot_id
    assert manifest["language"] == "en"
    assert manifest["discovered_count"] == 1528
    assert len(manifest["articles"]) == 1370
    assert len(manifest["skipped"]) == 158
    assert manifest["failures"] == []
    assert config.support_data.demo_now.isoformat() == "2026-08-28T17:00:00+00:00"


def test_scenarios_keep_runtime_expectations_as_evaluation_only() -> None:
    scenarios = load_jsonl(ROOT / "eval" / "scenarios.jsonl")

    for scenario in scenarios:
        assert "expected" in scenario
        assert "action" in scenario["expected"]
        assert "must_cite" in scenario["expected"]
        if scenario["scenario_id"] != "SC-09-no-kb-coverage":
            assert "must_use_tools" in scenario["expected"]
        assert "must" in scenario["expected"]
        assert "must_not" in scenario["expected"]
        assert "expected" not in scenario["opening_message"]
        assert "scenario_id" not in scenario["opening_message"]

