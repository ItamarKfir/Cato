from __future__ import annotations

import csv
import hashlib
import json
import statistics
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from backend.app.agents.models import Principal, PrincipalTrust
from backend.app.agents.tools.models import ToolResult, ToolStatus
from backend.app.config import AppConfig


class TelemetryTools:
    def __init__(self, config: AppConfig) -> None:
        self._root = Path(config.support_data.root) / "telemetry"
        self._demo_now = config.support_data.demo_now

    def list_sites(self, principal: Principal) -> ToolResult:
        if principal.trust is not PrincipalTrust.AUTHENTICATED:
            return self._forbidden("list_sites")
        sites = self._all_sites()
        authorized = self._authorized_sites(principal, sites)
        return self._ok(
            "list_sites",
            "sites.json",
            {"count": len(authorized), "sites": authorized},
        )

    def get_site_status(self, principal: Principal, site_id: str) -> ToolResult:
        site = self._site(principal, site_id)
        if isinstance(site, ToolResult):
            return site
        return self._ok("get_site_status", f"sites.json:{site_id}", site)

    def get_link_quality(
        self,
        principal: Principal,
        site_id: str,
        *,
        window_hours: int = 24,
    ) -> ToolResult:
        if isinstance((site := self._site(principal, site_id)), ToolResult):
            return site
        if not 1 <= window_hours <= 24:
            return self._invalid("get_link_quality", "window_hours must be 1-24")
        path = self._root / "link_quality" / f"{site_id}.csv"
        if not path.exists():
            return self._not_found("get_link_quality", site_id)
        start = self._demo_now - timedelta(hours=window_hours)
        rows = []
        with path.open("r", encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                timestamp = _timestamp(row["ts"])
                if start <= timestamp <= self._demo_now:
                    rows.append(
                        {
                            **row,
                            "packet_loss_pct": float(row["packet_loss_pct"]),
                            "latency_ms": float(row["latency_ms"]),
                            "jitter_ms": float(row["jitter_ms"]),
                            "upstream_mbps": float(row["upstream_mbps"]),
                            "downstream_mbps": float(row["downstream_mbps"]),
                        }
                    )
        if not rows:
            return self._ok(
                "get_link_quality",
                path.as_posix(),
                {
                    "site_id": site_id,
                    "requested_start": start.isoformat(),
                    "actual_start": None,
                    "actual_end": None,
                    "coverage_hours": 0,
                    "links": {},
                },
            )
        links: dict[str, dict[str, Any]] = {}
        for link in sorted({row["link"] for row in rows}):
            selected = [row for row in rows if row["link"] == link]
            links[link] = {
                "samples": len(selected),
                "packet_loss_pct": _metrics(
                    [row["packet_loss_pct"] for row in selected]
                ),
                "latency_ms": _metrics([row["latency_ms"] for row in selected]),
                "jitter_ms": _metrics([row["jitter_ms"] for row in selected]),
                "upstream_mbps": _metrics(
                    [row["upstream_mbps"] for row in selected]
                ),
                "downstream_mbps": _metrics(
                    [row["downstream_mbps"] for row in selected]
                ),
            }
        actual_start = min(_timestamp(row["ts"]) for row in rows)
        actual_end = max(_timestamp(row["ts"]) for row in rows)
        return self._ok(
            "get_link_quality",
            path.as_posix(),
            {
                "site_id": site_id,
                "requested_start": start.isoformat(),
                "actual_start": actual_start.isoformat(),
                "actual_end": actual_end.isoformat(),
                "coverage_hours": (actual_end - actual_start).total_seconds() / 3600,
                "links": links,
            },
        )

    def get_events(
        self,
        principal: Principal,
        site_id: str,
        *,
        event_type: str | None = None,
        window_hours: int = 24,
        limit: int = 100,
    ) -> ToolResult:
        if isinstance((site := self._site(principal, site_id)), ToolResult):
            return site
        if not 1 <= window_hours <= 24:
            return self._invalid("get_events", "window_hours must be 1-24")
        if not 1 <= limit <= 100:
            return self._invalid("get_events", "limit must be 1-100")
        path = self._root / "events" / f"{site_id}.jsonl"
        if not path.exists():
            return self._not_found("get_events", site_id)
        start = self._demo_now - timedelta(hours=window_hours)
        events = []
        with path.open("r", encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                event = json.loads(line)
                timestamp = _timestamp(event["ts"])
                if timestamp < start or timestamp > self._demo_now:
                    continue
                if event_type and event.get("event_type") != event_type:
                    continue
                stable = hashlib.sha256(line.encode("utf-8")).hexdigest()[:20]
                events.append({**event, "evidence_id": f"event:{stable}"})
        events = events[-limit:]
        return self._ok(
            "get_events",
            path.as_posix(),
            {
                "site_id": site_id,
                "event_type": event_type,
                "count": len(events),
                "requested_start": start.isoformat(),
                "events": events,
            },
        )

    def get_bgp_status(self, principal: Principal, site_id: str) -> ToolResult:
        return self._get_json_status(principal, site_id, "bgp_status", "get_bgp_status")

    def get_ipsec_status(self, principal: Principal, site_id: str) -> ToolResult:
        return self._get_json_status(
            principal, site_id, "ipsec_status", "get_ipsec_status"
        )

    def get_client_diagnostics(
        self,
        principal: Principal,
        user_email: str | None = None,
    ) -> ToolResult:
        if principal.trust is not PrincipalTrust.AUTHENTICATED:
            return self._forbidden("get_client_diagnostics")
        email = user_email or principal.requester_email
        if email != principal.requester_email:
            return self._forbidden("get_client_diagnostics")
        path = self._root / "clients" / f"{email}.json"
        if not path.exists():
            return self._not_found("get_client_diagnostics", email)
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("customer_id") != principal.account_id:
            return self._forbidden("get_client_diagnostics")
        return self._ok("get_client_diagnostics", path.as_posix(), data)

    def _get_json_status(
        self,
        principal: Principal,
        site_id: str,
        folder: str,
        tool_name: str,
    ) -> ToolResult:
        if isinstance((site := self._site(principal, site_id)), ToolResult):
            return site
        path = self._root / folder / f"{site_id}.json"
        if not path.exists():
            return self._not_found(tool_name, site_id)
        return self._ok(tool_name, path.as_posix(), json.loads(path.read_text(encoding="utf-8")))

    def _site(self, principal: Principal, site_id: str) -> dict | ToolResult:
        if principal.trust is not PrincipalTrust.AUTHENTICATED:
            return self._forbidden("site_authorization")
        if principal.authorized_site_ids and site_id not in principal.authorized_site_ids:
            return self._forbidden("site_authorization")
        for site in self._all_sites():
            if site["site_id"] == site_id:
                if site["customer_id"] != principal.account_id:
                    return self._forbidden("site_authorization")
                return site
        return self._not_found("site_authorization", site_id)

    def _authorized_sites(
        self,
        principal: Principal,
        sites: list[dict],
    ) -> list[dict]:
        return [
            site
            for site in sites
            if site["customer_id"] == principal.account_id
            and (
                not principal.authorized_site_ids
                or site["site_id"] in principal.authorized_site_ids
            )
        ]

    def _all_sites(self) -> list[dict]:
        payload = json.loads(
            (self._root / "sites.json").read_text(encoding="utf-8")
        )
        return payload["sites"]

    def _ok(self, tool: str, source_ref: str, data: Any) -> ToolResult:
        return ToolResult(
            tool_name=tool,
            status=ToolStatus.OK,
            evidence_id=hashlib.sha256(
                f"{tool}:{source_ref}:{json.dumps(data,sort_keys=True,default=str)}".encode(
                    "utf-8"
                )
            ).hexdigest()[:24],
            source_ref=source_ref,
            data=data,
        )

    def _forbidden(self, tool: str) -> ToolResult:
        return ToolResult(
            tool_name=tool,
            status=ToolStatus.FORBIDDEN,
            error="requested data is outside the trusted principal scope",
        )

    def _not_found(self, tool: str, source: str) -> ToolResult:
        return ToolResult(
            tool_name=tool,
            status=ToolStatus.NOT_FOUND,
            source_ref=source,
            error=f"{source} not found",
        )

    def _invalid(self, tool: str, error: str) -> ToolResult:
        return ToolResult(
            tool_name=tool,
            status=ToolStatus.INVALID_INPUT,
            error=error,
        )


def _timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _metrics(values: list[float]) -> dict[str, float]:
    return {
        "min": min(values),
        "avg": round(statistics.fmean(values), 3),
        "max": max(values),
    }

