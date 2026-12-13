from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

from backend.app.operations import (
    daily_operations_report,
    render_operations_markdown,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--as-of",
        type=datetime.fromisoformat,
        help="ISO-8601 report timestamp",
    )
    parser.add_argument(
        "--output-dir",
        default="reports",
        type=Path,
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = daily_operations_report(args.as_of)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "daily_operations.json").write_text(
        json.dumps(report, indent=2, default=str),
        encoding="utf-8",
    )
    (args.output_dir / "daily_operations.md").write_text(
        render_operations_markdown(report),
        encoding="utf-8",
    )
    print(f"Wrote daily operations report to {args.output_dir}")


if __name__ == "__main__":
    main()
