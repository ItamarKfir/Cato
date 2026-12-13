from __future__ import annotations

from typing import Any

import streamlit as st

from frontend.theme import status_pill


def render_conversation(events: list[dict[str, Any]]) -> None:
    latest_clarification = max(
        (
            index
            for index, event in enumerate(events)
            if event.get("event_type") == "response"
            and event.get("payload", {}).get("action") == "needs_info"
        ),
        default=-1,
    )
    for index, event in enumerate(events):
        payload = event.get("payload", {})
        role = event.get("role", "assistant")
        with st.chat_message("user" if role == "customer" else "assistant"):
            st.markdown(payload.get("text") or "")
            action = payload.get("action")
            if action:
                label, tone = _action_label(action)
                st.markdown(
                    status_pill(label, tone),
                    unsafe_allow_html=True,
                )
            action_result = payload.get("action_result") or {}
            if action_result.get("ticket_id"):
                if action_result.get("ticket_reused"):
                    st.success(
                        f"Support ticket {action_result['ticket_id']} was updated "
                        "with the latest conversation evidence and remains open."
                    )
                else:
                    st.success(
                        f"Support ticket {action_result['ticket_id']} was created. "
                        "It includes the conversation, active site, evidence and "
                        "specialist handoff reason."
                    )
                st.caption(
                    f"Ticket status: {action_result.get('ticket_status', 'open')}"
                )
            if action == "needs_info":
                question = payload.get("follow_up_question")
                if question:
                    st.caption(f"To continue: {question}")
                missing_scope = payload.get("missing_scope") or []
                site_options = [
                    citation
                    for citation in payload.get("site_options") or []
                    if citation.get("site_id")
                ]
                if (
                    index == latest_clarification
                    and "site_id" in missing_scope
                    and site_options
                ):
                    st.markdown("**Choose a site**")
                    columns = st.columns(len(site_options))
                    for column, site in zip(columns, site_options):
                        with column:
                            label = (
                                f"{site.get('name', 'Site')} "
                                f"({site['site_id']})"
                            )
                            if st.button(
                                label,
                                key=f"site-{event.get('event_id')}-{site['site_id']}",
                                use_container_width=True,
                            ):
                                st.session_state["suggested_prompt"] = site["site_id"]
            citations = _display_citations(payload.get("citations") or [])
            if citations:
                with st.expander(
                    f"{len(citations)} verified source"
                    f"{'s' if len(citations) != 1 else ''}",
                    expanded=False,
                ):
                    for citation in citations:
                        source = citation.get("source_id", "source")
                        section = citation.get("section")
                        tool = citation.get("tool_name")
                        label = f"**{source}**"
                        if section:
                            label += f" · {section}"
                        elif tool:
                            label += f" · `{tool}`"
                        st.markdown(f"- {label}")


def render_error(error: str) -> None:
    st.error(error)


def _display_citations(citations: list[dict]) -> list[dict]:
    unique = []
    seen = set()
    for citation in citations:
        if citation.get("source_type") == "tool":
            continue
        key = (
            citation.get("source_type"),
            citation.get("source_id"),
            citation.get("section"),
        )
        if key in seen:
            continue
        seen.add(key)
        unique.append(citation)
    return unique


def _action_label(action: str) -> tuple[str, str]:
    return {
        "needs_info": ("I need one more detail", "warning"),
        "human_approval": ("Human approval required", "warning"),
        "escalate_human": ("Support specialist notified", "danger"),
        "escalate_sev1": ("Sev-1 escalation", "danger"),
        "auto_resolve": ("Grounded answer", "success"),
    }.get(action, (action.replace("_", " ").title(), "primary"))
