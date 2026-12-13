from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import httpx


DEFAULT_RESTART = "docker compose --profile application restart backend"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--restart-command",
        default=os.getenv("PERSISTENCE_RESTART_COMMAND", DEFAULT_RESTART),
    )
    parser.add_argument("--keep-data", action="store_true")
    parser.add_argument("--output", type=Path, default=Path("reports/persistence_restart.json"))
    return parser.parse_args()


def request(
    client: httpx.Client,
    method: str,
    path: str,
    *,
    token: str,
    reviewer: bool = False,
    **kwargs,
):
    header = "X-Reviewer-Token" if reviewer else "X-Customer-Token"
    response = client.request(method, path, headers={header: token}, **kwargs)
    response.raise_for_status()
    return response.json()


def wait_for_health(base_url: str) -> None:
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        try:
            response = httpx.get(f"{base_url}/health", timeout=5)
            if response.status_code == 200:
                return
        except httpx.HTTPError:
            pass
        time.sleep(2)
    raise RuntimeError("backend did not become healthy after restart")


def main() -> None:
    args = parse_args()
    base_url = os.getenv("CATO_API_URL", "http://127.0.0.1:8000")
    conversation_id = f"persistence-{uuid4().hex}"
    customer_token = "demo-meridian"
    reviewer_token = "demo-billing"
    with httpx.Client(base_url=base_url, timeout=120) as client:
        first = request(
            client,
            "POST",
            f"/chat/{conversation_id}",
            token=customer_token,
            json={
                "message": (
                    "Please request review of a service credit for incident "
                    "INC-4471. Verify the incident before submitting it."
                )
            },
        )
        approval_id = first.get("approval_id")
        if not approval_id:
            raise RuntimeError("approval-gated scenario did not create an approval")

        subprocess.run(args.restart_command, shell=True, check=True)
        wait_for_health(base_url)

        approval_before = request(
            client,
            "GET",
            f"/approvals/{approval_id}",
            token=reviewer_token,
            reviewer=True,
        )
        history_after = request(
            client,
            "GET",
            f"/chat/{conversation_id}",
            token=customer_token,
        )
        decision = request(
            client,
            "POST",
            f"/approvals/{approval_id}/approve",
            token=reviewer_token,
            reviewer=True,
            json={
                "expected_revision": approval_before["revision"],
                "reason": "Persistence verification through the approval gate.",
            },
        )
        approval_after = request(
            client,
            "GET",
            f"/approvals/{approval_id}",
            token=reviewer_token,
            reviewer=True,
        )
        history_after_decision = request(
            client,
            "GET",
            f"/chat/{conversation_id}",
            token=customer_token,
        )
        if approval_after["status"] != "approved":
            raise RuntimeError("approval decision did not persist")
        if len(history_after_decision) < 3:
            raise RuntimeError("review decision was not appended to the conversation")
        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "conversation_id": conversation_id,
            "approval_id": approval_id,
            "restart_command": args.restart_command,
            "history_events_after_restart": len(history_after),
            "history_events_after_decision": len(history_after_decision),
            "approval_status_before": approval_before["status"],
            "approval_status_after": approval_after["status"],
            "execution_status_after": approval_after["execution_status"],
            "passed": True,
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
        if not args.keep_data:
            request(
                client,
                "DELETE",
                f"/chat/{conversation_id}",
                token=customer_token,
            )
    print(f"Persistence verification passed: {args.output}")


if __name__ == "__main__":
    main()
