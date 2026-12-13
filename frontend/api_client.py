from __future__ import annotations

import os
from typing import Any

import httpx

API_URL = os.getenv("CATO_API_URL", "http://localhost:8000")


class ApiClient:
    def __init__(self, customer_token: str | None = None, reviewer_token: str | None = None) -> None:
        self.customer_token = customer_token
        self.reviewer_token = reviewer_token

    def _headers(self, reviewer: bool = False) -> dict[str, str]:
        if reviewer:
            return {"X-Reviewer-Token": self.reviewer_token or ""}
        return {"X-Customer-Token": self.customer_token or ""}

    def _request(self, method: str, path: str, *, reviewer: bool = False, **kwargs):
        try:
            response = httpx.request(
                method,
                f"{API_URL}{path}",
                headers=self._headers(reviewer),
                timeout=45,
                **kwargs,
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as error:
            detail = error.response.json().get("detail", error.response.text)
            raise RuntimeError(f"{error.response.status_code}: {detail}") from error
        except httpx.HTTPError as error:
            raise RuntimeError(f"API unavailable: {error}") from error

    def send_message(self, conversation_id: str, message: str) -> dict[str, Any]:
        return self._request(
            "POST",
            f"/chat/{conversation_id}",
            json={"message": message},
        )

    def get_chat(self, conversation_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/chat/{conversation_id}")

    def list_chat_sessions(self) -> list[dict[str, Any]]:
        return self._request("GET", "/chat/sessions")

    def clear_my_sessions(self) -> dict[str, Any]:
        return self._request("DELETE", "/chat/sessions")

    def clear_chat(self, conversation_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/chat/{conversation_id}")

    def reset_demo_data(self) -> dict[str, Any]:
        return self._request(
            "DELETE",
            "/chat/reset-demo",
            reviewer=True,
        )

    def list_approvals(self, status: str = "pending") -> list[dict[str, Any]]:
        return self._request(
            "GET",
            f"/approvals?status={status}",
            reviewer=True,
        )

    def list_support_tickets(self) -> list[dict[str, Any]]:
        return self._request("GET", "/tickets/handoffs", reviewer=True)

    def search_support_tickets(self, ticket_number: str) -> list[dict[str, Any]]:
        return self._request(
            "GET",
            "/tickets/search",
            reviewer=True,
            params={"q": ticket_number.strip()},
        )

    def get_approval(self, approval_id: str) -> dict[str, Any]:
        return self._request(
            "GET",
            f"/approvals/{approval_id}",
            reviewer=True,
        )

    def edit_approval(
        self,
        approval_id: str,
        expected_revision: int,
        patch: dict[str, Any],
        comment: str,
    ) -> dict[str, Any]:
        return self._request(
            "PATCH",
            f"/approvals/{approval_id}",
            reviewer=True,
            json={
                "expected_revision": expected_revision,
                "patch": patch,
                "comment": comment,
            },
        )

    def decide_approval(
        self,
        approval_id: str,
        decision: str,
        expected_revision: int,
        reason: str,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            f"/approvals/{approval_id}/{decision}",
            reviewer=True,
            json={
                "expected_revision": expected_revision,
                "reason": reason,
            },
        )

    def get_trace(self, conversation_id: str, turn_id: str) -> list[dict[str, Any]]:
        return self._request(
            "GET",
            f"/traces/{conversation_id}/{turn_id}",
            reviewer=True,
        )

    def get_daily_operations(self) -> dict[str, Any]:
        return self._request("GET", "/operations/daily", reviewer=True)
