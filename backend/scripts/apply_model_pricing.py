from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

from backend.scripts.eval_scenarios import render_markdown as render_scenario_markdown
from backend.scripts.export_answers import render_markdown as render_answers_markdown


DEFAULT_PRICE_SOURCE = (
    "https://aistudio.google.com/docs/models/gemini-3.5-flash-lite"
)


def _cost(
    value: dict,
    input_rate: float,
    output_rate: float,
) -> None:
    input_tokens = value.get("input_tokens")
    output_tokens = value.get("output_tokens")
    if input_tokens is not None and output_tokens is not None:
        value["estimated_cost_usd"] = (
            input_tokens * input_rate + output_tokens * output_rate
        ) / 1_000_000


def _apply(value, input_rate: float, output_rate: float) -> None:
    if isinstance(value, dict):
        if "agent_name" in value and "input_tokens" in value and "output_tokens" in value:
            _cost(value, input_rate, output_rate)
        for item in value.values():
            _apply(item, input_rate, output_rate)
    elif isinstance(value, list):
        for item in value:
            _apply(item, input_rate, output_rate)


def apply_pricing(report: dict, input_rate: float, output_rate: float) -> dict:
    _apply(report, input_rate, output_rate)
    report["pricing"] = {
        "model": report.get("model", "gemini-3.5-flash-lite"),
        "input_usd_per_million": input_rate,
        "output_usd_per_million": output_rate,
        "verified_on": date.today().isoformat(),
        "source": DEFAULT_PRICE_SOURCE,
        "basis": "Recorded provider token counts multiplied by configured model rates.",
    }
    return report


def main() -> None:
    load_dotenv()
    input_rate_text = os.getenv("CATO_INPUT_TOKEN_USD_PER_MILLION")
    output_rate_text = os.getenv("CATO_OUTPUT_TOKEN_USD_PER_MILLION")
    if not input_rate_text or not output_rate_text:
        raise RuntimeError(
            "CATO_INPUT_TOKEN_USD_PER_MILLION and "
            "CATO_OUTPUT_TOKEN_USD_PER_MILLION are required"
        )
    input_rate = float(input_rate_text)
    output_rate = float(output_rate_text)

    answers_path = Path("reports/answers_evaluation.json")
    answers = apply_pricing(
        json.loads(answers_path.read_text(encoding="utf-8")),
        input_rate,
        output_rate,
    )
    answers_path.write_text(json.dumps(answers, indent=2), encoding="utf-8")
    Path("Docs/submission/answers.md").write_text(
        render_answers_markdown(answers),
        encoding="utf-8",
    )

    scenarios_path = Path("reports/scenario_evaluation.json")
    scenarios = apply_pricing(
        json.loads(scenarios_path.read_text(encoding="utf-8")),
        input_rate,
        output_rate,
    )
    scenarios_path.write_text(
        json.dumps(scenarios, indent=2),
        encoding="utf-8",
    )
    Path("Docs/submission/scenario_evaluation.md").write_text(
        render_scenario_markdown(scenarios),
        encoding="utf-8",
    )

    for trace_path in Path("Docs/demo/traces").glob("*.json"):
        trace = apply_pricing(
            json.loads(trace_path.read_text(encoding="utf-8")),
            input_rate,
            output_rate,
        )
        trace_path.write_text(json.dumps(trace, indent=2), encoding="utf-8")

    print(
        f"Applied Gemini pricing at ${input_rate}/1M input and "
        f"${output_rate}/1M output."
    )


if __name__ == "__main__":
    main()
