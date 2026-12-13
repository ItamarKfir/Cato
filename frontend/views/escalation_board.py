from __future__ import annotations

import csv
from io import StringIO
from typing import Any

import streamlit as st

from frontend.api_client import ApiClient
from frontend.components.messages import render_error
from frontend.theme import apply_theme, shell_header, status_pill

EDITABLE_FIELDS = {
    "memo",
    "incident_ids",
    "period",
    "verification_notes",
    "reviewer_notes",
}

EDITABLE_FIELD_LABELS = {
    "memo": "Memo or case summary",
    "incident_ids": "Related incident IDs",
    "period": "Affected period",
    "verification_notes": "Separate verification confirmation",
    "reviewer_notes": "Internal reviewer notes",
}

EDITABLE_FIELD_HELP = {
    "memo": "Optional supporting summary. Do not include credentials or private customer data.",
    "incident_ids": "Enter incident IDs separated by commas, for example INC-4471, INC-4480.",
    "period": "For example: 21 Aug 2026, 00:00-06:00 UTC.",
    "verification_notes": "Record how the customer was verified through a trusted channel.",
    "reviewer_notes": "Add internal context that will help another reviewer understand the case.",
}

CHECK_STATUS_LABELS = {
    "met": "Verified",
    "missing": "Not confirmed",
    "blocked": "Blocked",
    "needs_review": "Confirm before deciding",
}

REVIEWERS = {
    "Billing reviewer": "demo-billing",
    "Identity reviewer": "demo-identity",
    "Security reviewer": "demo-security",
    "Incident reviewer": "demo-incident",
    "Support reviewer": "demo-support",
}


def _open_daily_report() -> None:
    st.session_state["reviewer_role"] = "Support reviewer"
    st.session_state["reviewer_category"] = "Operations"


def render() -> None:
    apply_theme()
    shell_header(
        "Escalation Board",
        "Inspect the case, verify the evidence, and make an accountable decision.",
    )
    with st.sidebar:
        st.markdown(
            '<div class="cato-sidebar-section-label">Reviewer account</div>',
            unsafe_allow_html=True,
        )
        reviewer_name = st.selectbox(
            "Selected reviewer role",
            list(REVIEWERS),
            label_visibility="collapsed",
            key="reviewer_role",
        )
        token = REVIEWERS[reviewer_name]
        st.caption("Permissions are enforced by the backend.")
        if st.button(
            "Open daily ticket report",
            key="sidebar-open-operations-report",
            type="primary",
            use_container_width=True,
            on_click=_open_daily_report,
        ):
            pass

    client = ApiClient(reviewer_token=token)
    if reviewer_name == "Support reviewer":
        st.sidebar.markdown(
            '<div class="cato-sidebar-section-label">Demo data</div>',
            unsafe_allow_html=True,
        )
        if st.sidebar.button(
            "Reset all demo activity",
            use_container_width=True,
            type="secondary",
            help=(
                "Delete generated chats, approvals, AI tickets, traces, actions "
                "and checkpoints. Seeded assignment data remains."
            ),
        ):
            st.session_state["confirm_reset_demo"] = True
        if st.session_state.get("confirm_reset_demo"):
            st.sidebar.warning(
                "This deletes generated demo activity for every customer account."
            )
            reset_cancel, reset_confirm = st.sidebar.columns(2)
            with reset_cancel:
                if st.button("Cancel", key="cancel-reset-demo"):
                    st.session_state.pop("confirm_reset_demo", None)
                    st.rerun()
            with reset_confirm:
                if st.button(
                    "Reset now",
                    key="confirm-reset-demo",
                    type="primary",
                ):
                    try:
                        result = client.reset_demo_data()
                        st.session_state.pop("confirm_reset_demo", None)
                        st.session_state.pop("customer_conversation_id", None)
                        st.success(
                            "Demo activity was reset. "
                            f"{result['deleted'].get('ai_support_tickets', 0)} "
                            "generated tickets were deleted."
                        )
                        st.rerun()
                    except RuntimeError as error:
                        render_error(str(error))
    if reviewer_name == "Support reviewer":
        category = st.radio(
            "Category",
            ["Support tickets", "Approvals", "Operations"],
            horizontal=True,
            key="reviewer_category",
        )
        if category == "Support tickets":
            _support_tickets(client)
            return
        if category == "Operations":
            _operations(client)
            return

    summary_left, summary_right = st.columns([1, 3])
    with summary_left:
        status = st.selectbox(
            "Queue status",
            ["pending", "approved", "rejected"],
        )
    try:
        approvals = client.list_approvals(status)
    except RuntimeError as error:
        render_error(str(error))
        return
    with summary_right:
        st.markdown(
            f'<div class="cato-card"><strong>{len(approvals)}</strong> '
            f'<span class="cato-muted">{status} requests in this reviewer queue</span></div>',
            unsafe_allow_html=True,
        )

    if not approvals:
        st.success(f"No {status} approvals for this reviewer role.")
        return

    approval_options = {
        (
            f"{item['action_type'].replace('_', ' ').title()} · "
            f"{item['account_id']} · {item['approval_id'][:8]}"
        ): item["approval_id"]
        for item in approvals
    }
    selected_label = st.selectbox("Select case", list(approval_options))
    approval_id = approval_options[selected_label]
    try:
        approval = client.get_approval(approval_id)
    except RuntimeError as error:
        render_error(str(error))
        return

    context = approval.get("review_context") or {}
    decision = context.get("decision") or {}
    if context.get("completeness") == "limited":
        st.warning(
            "The originating turn has limited or no durable context. "
            "Do not approve from this payload alone; reject or request a new, "
            "fully traced case."
        )

    _case_header(approval, context)

    case_tab, evidence_tab, conversation_tab, action_tab = st.tabs(
        ["Case brief", "Evidence & policy", "Conversation & trace", "Decision"]
    )
    with case_tab:
        _case_brief(approval, context, decision)
    with evidence_tab:
        _evidence(approval, context)
    with conversation_tab:
        _conversation(context)
    with action_tab:
        _decision_panel(client, approval, context, decision)


def _support_tickets(client: ApiClient) -> None:
    st.markdown("### Support tickets")
    st.caption(
        "Complete support inventory: supplied tickets plus AI-created or AI-updated tickets."
    )
    search_query = st.text_input(
        "Search ticket number",
        placeholder="Example: TCK-AI-ACEBE540ABCE",
    )
    search_clicked = st.button(
        "Search",
        use_container_width=False,
        disabled=not search_query.strip(),
    )
    try:
        if search_clicked:
            tickets = client.search_support_tickets(search_query)
        else:
            tickets = client.list_support_tickets()
    except RuntimeError as error:
        render_error(str(error))
        return
    if not tickets:
        st.info(
            "No matching tickets."
            if search_clicked
            else "No support tickets."
        )
        return

    st.caption(f"{len(tickets)} ticket{'s' if len(tickets) != 1 else ''} found.")
    options = {
        (
            f"{ticket['ticket_id']} · {ticket['status']} · "
            f"{ticket['company']}"
        ): ticket
        for ticket in tickets
    }
    ticket = options[
        st.selectbox(
            "Select ticket",
            list(options),
        )
    ]
    st.markdown("#### Ticket details")
    st.write("**Subject:**", ticket["subject"])
    st.write("**Ticket number:**", ticket["ticket_id"])
    st.write("**Status:**", ticket["status"])
    st.write("**Account:**", ticket["account_id"])
    st.write("**Requester:**", ticket["requester_email"])
    st.write("**Site:**", ticket.get("site_id") or "Not specified")
    st.write("**Priority:**", ticket["priority"])
    st.write("**Product area:**", ticket["product_area"])
    st.write("**Channel:**", ticket.get("channel") or "ai_chat")
    if ticket.get("conversation_id") and ticket.get("channel") != "ai_chat":
        st.caption("Existing seeded ticket updated from the AI conversation.")
    st.write("**Created:**", ticket["created_at"])
    if ticket.get("body"):
        st.markdown("**Ticket body:**")
        st.code(ticket["body"], language="json")
    if ticket.get("conversation_id"):
        st.write("**Conversation:**", ticket["conversation_id"])
    if ticket.get("turn_id"):
        st.write("**Turn:**", ticket["turn_id"])
    if ticket.get("request"):
        st.write("**Customer request:**", ticket["request"])
    if ticket.get("customer_goal"):
        st.write("**Customer goal:**", ticket["customer_goal"])
    if ticket.get("reason"):
        st.write("**Handoff reason:**", ticket["reason"])


def _operations(client: ApiClient) -> None:
    st.markdown("### Daily operations")
    st.caption("Live summary from support tickets, approvals, traces and conversations.")
    try:
        report = client.get_daily_operations()
    except RuntimeError as error:
        render_error(str(error))
        return
    summary = report["summary"]
    columns = st.columns(4)
    metrics = (
        ("Open tickets", summary["open_tickets"]),
        ("Pending approvals", summary["pending_approvals"]),
        ("P1/P2 escalations", summary["escalations"]),
        ("AI-created tickets", summary["generated_tickets"]),
    )
    for column, (label, value) in zip(columns, metrics):
        column.metric(label, value)
    left, right = st.columns(2)
    with left:
        st.markdown("#### Queue by priority")
        if report["tickets_by_priority"]:
            st.bar_chart(report["tickets_by_priority"])
        else:
            st.caption("No open tickets.")
    with right:
        st.markdown("#### Approval status")
        if report["approvals_by_status"]:
            st.bar_chart(report["approvals_by_status"])
        else:
            st.caption("No approval records.")
    breached = [
        row
        for row in report["sla_state"]
        if "breached" in {
            row["first_response_state"],
            row["resolution_state"],
        }
    ]
    st.markdown("#### SLA exposure")
    st.caption(
        f"{len(breached)} ticket{'s' if len(breached) != 1 else ''} "
        "currently exceed a response or resolution target."
    )
    show_sla = st.session_state.get("operations_show_sla", False)
    if st.button(
        (
            f"Hide SLA breaches ({len(breached)})"
            if show_sla
            else f"View SLA breaches ({len(breached)})"
        ),
        key="show-sla-breaches",
        type="secondary",
        disabled=not breached,
    ):
        st.session_state["operations_show_sla"] = not st.session_state.get(
            "operations_show_sla",
            False,
        )
    if st.session_state.get("operations_show_sla", False):
        st.dataframe(
            [
                {
                    "Ticket": row["ticket_id"],
                    "Priority": row["priority"],
                    "First response": row["first_response_state"],
                    "Resolution": row["resolution_state"],
                    "Update": row["update_state"],
                }
                for row in breached
            ],
            hide_index=True,
            use_container_width=True,
            height=320,
        )

    queue = report.get("ticket_queue") or []
    st.markdown("#### Ticket report")
    st.caption(
        f"{len(queue)} open tickets. Open the scrollable table for details or export CSV."
    )
    action_left, action_right = st.columns([1, 1])
    with action_left:
        show_queue = st.session_state.get("operations_show_queue", False)
        if st.button(
            (
                f"Hide ticket queue ({len(queue)})"
                if show_queue
                else f"View ticket queue ({len(queue)})"
            ),
            key="show-ticket-queue",
            type="primary",
            disabled=not queue,
            use_container_width=True,
        ):
            st.session_state["operations_show_queue"] = not st.session_state.get(
                "operations_show_queue",
                False,
            )
    with action_right:
        st.download_button(
            "Download CSV",
            data=_ticket_csv(queue),
            file_name=f"cato-open-tickets-{report['generated_at'][:10]}.csv",
            mime="text/csv",
            key="download-ticket-csv",
            disabled=not queue,
            use_container_width=True,
        )
    if st.session_state.get("operations_show_queue", False):
        search = st.text_input(
            "Filter ticket queue",
            placeholder="Ticket number, company, account, subject, request...",
            key="operations-ticket-filter",
        )
        rows = _ticket_rows(queue, search)
        st.caption(f"{len(rows)} of {len(queue)} tickets shown.")
        st.dataframe(
            rows,
            hide_index=True,
            use_container_width=True,
            height=460,
            column_config={
                "Request": st.column_config.TextColumn(width="large"),
                "Subject": st.column_config.TextColumn(width="medium"),
            },
        )
    st.caption(report["clock"])


def _ticket_rows(
    tickets: list[dict[str, Any]],
    query: str = "",
) -> list[dict[str, Any]]:
    normalized = query.strip().casefold()
    rows = [
        {
            "Ticket": ticket["ticket_id"],
            "Priority": ticket["priority"],
            "Company": ticket["company"],
            "Account": ticket["account_id"],
            "Site": ticket.get("site_id") or "",
            "Status": ticket["status"],
            "Product area": ticket["product_area"],
            "Subject": ticket["subject"],
            "Request": ticket["request"],
            "Requester": ticket["requester_email"],
            "First response": ticket["first_response_state"],
            "Resolution": ticket["resolution_state"],
            "Update": ticket["update_state"],
            "Created": ticket["created_at"],
        }
        for ticket in tickets
    ]
    if not normalized:
        return rows
    return [
        row
        for row in rows
        if normalized in " ".join(str(value) for value in row.values()).casefold()
    ]


def _ticket_csv(tickets: list[dict[str, Any]]) -> str:
    rows = _ticket_rows(tickets)
    output = StringIO()
    if not rows:
        return output.getvalue()
    writer = csv.DictWriter(output, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def _case_header(approval: dict[str, Any], context: dict[str, Any]) -> None:
    account = context.get("account") or {}
    company = account.get("company") or approval["account_id"]
    st.markdown(
        (
            '<div class="cato-card">'
            f'{status_pill(approval["status"].title(), _tone(approval["status"]))}'
            f' <strong>{company}</strong>'
            f' <span class="cato-muted">· {approval["action_type"].replace("_", " ")}'
            f' · revision {approval["revision"]}</span></div>'
        ),
        unsafe_allow_html=True,
    )
    triage = context.get("triage") or {}
    metrics = (
        ("Account", approval["account_id"]),
        ("Tier", account.get("tier", "Unknown")),
        ("Priority", triage.get("priority") or "Unassigned"),
        ("Required role", approval["required_role"]),
        ("Execution", approval["execution_status"]),
    )
    st.markdown(
        '<div class="cato-summary-grid">'
        + "".join(
            f'<div><span>{label}</span><strong>{value}</strong></div>'
            for label, value in metrics
        )
        + "</div>",
        unsafe_allow_html=True,
    )


def _case_brief(
    approval: dict[str, Any],
    context: dict[str, Any],
    decision: dict[str, Any],
) -> None:
    left, right = st.columns([1.4, 1])
    with left:
        st.markdown("### Case summary")
        st.markdown(
            '<div class="cato-card">'
            f'<strong>Customer request</strong><br>'
            f'{_escape(context.get("customer_request") or "No originating customer message is attached.")}'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown("### Agent recommendation")
        recommendation = (
            context.get("assistant_recommendation")
            or "No recommendation is attached."
        )
        parsed = _recommendation_sections(recommendation)
        recommendation_html = "".join(
            f"<p><strong>{_escape(label)}</strong><br>"
            f"{_escape(value).replace(chr(10), '<br>')}</p>"
            for label, value in parsed
        )
        sources = context.get("recommendation_sources") or []
        if sources:
            source_labels = ", ".join(
                source.get("source_id") or "Unknown source"
                for source in sources
            )
            recommendation_html += (
                f"<p><strong>Sources</strong><br>{_escape(source_labels)}</p>"
            )
        resolution = context.get("resolution") or {}
        limitations = resolution.get("limitations") or []
        if limitations:
            recommendation_html += (
                "<p><strong>Outstanding limitations</strong><br>"
                + "<br>".join(_escape(item) for item in limitations)
                + "</p>"
            )
        st.markdown(
            f'<div class="cato-card">{recommendation_html}</div>',
            unsafe_allow_html=True,
        )
        confidence = context.get("recommendation_confidence")
        if confidence is not None:
            st.progress(confidence / 100, text=f"Confidence: {confidence}/100")
            st.caption(
                "Confidence in the recommendation, not probability that the "
                "customer's claim is correct."
            )
    with right:
        st.markdown("### Review guidance")
        triage = context.get("triage") or {}
        st.markdown(
            '<div class="cato-card">'
            f'<strong>Requester</strong><br>{_escape(approval["requester_email"])}'
            f'<br><br><strong>Area / intent</strong><br>'
            f'{_escape(str(triage.get("product_area") or "Unknown"))} · '
            f'{_escape(str(triage.get("intent") or "Unknown"))}'
            f'<br><br><strong>Sites / repeat contact</strong><br>'
            f'{_escape(", ".join(triage.get("site_ids") or []) or "Not specified")} · '
            f'{"Yes" if triage.get("repeat_contact") else "No"}'
            '</div>',
            unsafe_allow_html=True,
        )
        verification = context.get("verification") or {}
        registered = verification.get("requester_is_registered_admin")
        if registered is True:
            st.success("Requester matches the registered admin contact.")
        elif registered is False:
            st.warning("Requester does not match the registered admin contact.")
        else:
            st.info("Requester verification status is unavailable.")

        sla = context.get("sla")
        if sla:
            st.markdown("#### SLA")
            st.write("First response", sla.get("first_response"))
            st.write("Resolution target", sla.get("resolution_target"))
            st.write("Update cadence", sla.get("update_cadence"))
            st.caption("Pending approval does not pause the SLA clock.")

        if decision.get("risk"):
            st.warning(f"**Decision risk:** {decision['risk']}")
        if decision.get("proposed_effect"):
            st.info(f"**If approved:** {decision['proposed_effect']}")

        sites = context.get("sites") or []
        if sites:
            with st.expander("Authorized account sites", expanded=False):
                for site in sites:
                    st.write(
                        f"**{site.get('name', site.get('site_id'))}** · "
                        f"{site.get('site_id')} · {site.get('country')} · "
                        f"{site.get('status')}"
                    )
        tickets = context.get("ticket_history") or []
        if tickets:
            with st.expander(
                f"{len(tickets)} prior ticket"
                f"{'s' if len(tickets) != 1 else ''}",
                expanded=False,
            ):
                for ticket in tickets:
                    st.markdown(
                        f"**{ticket.get('ticket_id')}** · "
                        f"{ticket.get('status')} · "
                        f"{ticket.get('created_at', '')[:10]}"
                    )
                    st.caption(ticket.get("subject") or "")
                    if ticket.get("body"):
                        st.write(ticket["body"])


def _evidence(approval: dict[str, Any], context: dict[str, Any]) -> None:
    groups = context.get("evidence") or {}
    labels = {
        "policy": "Policies",
        "public_kb": "Knowledge base",
        "telemetry": "Telemetry & diagnostics",
        "account_and_history": "Account & history",
        "other": "Other evidence",
    }
    has_evidence = False
    for key, label in labels.items():
        items = groups.get(key) or []
        if not items:
            continue
        has_evidence = True
        st.markdown(f"### {label}")
        for item in items:
            title = item.get("source_id") or item.get("evidence_id") or "Evidence"
            subtitle = item.get("section") or item.get("tool_name")
            with st.expander(
                f"{title}{f' · {subtitle}' if subtitle else ''}",
                expanded=False,
            ):
                st.write(
                    "**Type:**",
                    item.get("source_type", "unknown"),
                )
                if item.get("detail"):
                    st.write(item["detail"])
                st.json(
                    {
                        key: value
                        for key, value in item.items()
                        if key != "detail"
                    }
                )
    if not has_evidence:
        st.error(
            "No durable evidence references are attached. This case is not ready "
            "for an evidence-based approval."
        )

    policies = context.get("policies") or []
    if policies:
        st.markdown("### Applicable policy text")
        for policy in policies:
            with st.expander(policy.get("policy_id") or "Policy", expanded=True):
                st.write(policy.get("text") or "Policy text unavailable.")
                if policy.get("source_ref"):
                    st.caption(policy["source_ref"])

    knowledge = context.get("knowledge") or {}
    diagnostics = context.get("diagnostics") or {}
    if knowledge:
        with st.expander("Agent knowledge findings", expanded=False):
            st.json(knowledge)
    if diagnostics:
        with st.expander("Agent diagnostic findings", expanded=False):
            st.json(diagnostics)
    st.caption(
        f"Approval ID: {approval['approval_id']} · Created: {approval.get('created_at', '')}"
    )


def _conversation(context: dict[str, Any]) -> None:
    st.markdown("### Originating turn")
    events = context.get("conversation") or []
    if not events:
        st.warning("No customer conversation was persisted for this approval.")
    for event in events:
        role = "user" if event.get("role") == "customer" else "assistant"
        with st.chat_message(role):
            payload = event.get("safe_payload") or {}
            if payload.get("text"):
                st.markdown(payload["text"])
            else:
                st.json(payload)
            st.caption(event.get("created_at", ""))

    st.markdown("### Durable execution trace")
    trace = context.get("trace") or []
    if trace:
        for event in trace:
            st.markdown(
                f"**{event['step_number'] + 1}. {event['node_or_tool']}** "
                f"— {event['status']} ({event['event_type']})"
            )
        with st.expander("Trace summary JSON", expanded=False):
            st.json(trace)
    else:
        st.warning(
            "No graph trace exists for this turn. Treat this as a legacy or "
            "incomplete review record."
        )


def _decision_panel(
    client: ApiClient,
    approval: dict[str, Any],
    context: dict[str, Any],
    decision: dict[str, Any],
) -> None:
    if approval["status"] != "pending":
        _completed_decision(approval)
        return

    left, right = st.columns([1, 1.35])
    with left:
        st.markdown("### Review checklist")
        st.caption("Confirm these requirements before making the decision.")
        checks = decision.get("checks") or []
        if not checks:
            st.warning("No action-specific checklist is available.")
        for check in checks:
            status = check.get("status", "needs_review")
            icon = {
                "met": "✓",
                "missing": "!",
                "blocked": "×",
                "needs_review": "?",
            }.get(status, "?")
            st.markdown(f"**{icon} {check['label']}**")
            st.caption(CHECK_STATUS_LABELS.get(status, "Needs review"))
        st.caption(
            "This checklist supports your decision; you remain responsible for "
            "verifying the case."
        )

    with right:
        st.markdown("### Request details")
        _action_summary(approval, decision)
        comment = st.text_area(
            "Decision reason",
            placeholder=(
                "Explain the evidence you checked and why you approve or reject. "
                "For example: identity confirmed through the registered contact."
            ),
            key=f"comment-{approval['approval_id']}",
        )
        if not comment.strip():
            st.caption("A decision reason is required before you can save or decide.")
        edit_patch = _review_edit_fields(approval)
        if edit_patch is None:
            st.caption("No additional review details are available to edit for this case.")
        edit, reject, approve = st.columns(3)
        with edit:
            if st.button(
                "Save review details",
                use_container_width=True,
                disabled=not comment.strip() or not edit_patch,
            ):
                try:
                    client.edit_approval(
                        approval["approval_id"],
                        approval["revision"],
                        edit_patch,
                        comment.strip(),
                    )
                    st.success("Review details saved. The case remains pending.")
                    st.rerun()
                except (RuntimeError, ValueError) as error:
                    render_error(str(error))
        with reject:
            if st.button(
                "Reject",
                use_container_width=True,
                disabled=not comment.strip(),
            ):
                try:
                    client.decide_approval(
                        approval["approval_id"],
                        "reject",
                        approval["revision"],
                        comment.strip(),
                    )
                    st.success("Request rejected.")
                    st.rerun()
                except RuntimeError as error:
                    render_error(str(error))
        with approve:
            if st.button(
                _approve_button_label(approval),
                type="primary",
                use_container_width=True,
                disabled=not comment.strip(),
            ):
                try:
                    client.decide_approval(
                        approval["approval_id"],
                        "approve",
                        approval["revision"],
                        comment.strip(),
                    )
                    st.success("Decision recorded and eligible action executed.")
                    st.rerun()
                except RuntimeError as error:
                    render_error(str(error))


def _editable_keys(approval: dict[str, Any]) -> tuple[str, ...]:
    action_type = approval.get("action_type", "")
    action_fields = {
        "credit_approval": (
            "memo",
            "incident_ids",
            "period",
            "verification_notes",
            "reviewer_notes",
        ),
        "credit_verification_review": (
            "memo",
            "incident_ids",
            "period",
            "verification_notes",
            "reviewer_notes",
        ),
        "mfa_reset_approval": ("verification_notes", "reviewer_notes"),
        "identity_verification_review": ("verification_notes", "reviewer_notes"),
        "security_handoff": ("reviewer_notes",),
    }.get(action_type, ())
    return tuple(
        field
        for field in action_fields
        if field in EDITABLE_FIELDS
    )


def _approve_button_label(approval: dict[str, Any]) -> str:
    action_type = approval.get("action_type", "")
    if action_type in {
        "credit_verification_review",
        "identity_verification_review",
    }:
        return "Approve verification"
    if action_type == "security_handoff":
        return "Approve security review"
    return "Approve request"


def _review_edit_fields(approval: dict[str, Any]) -> dict[str, Any] | None:
    fields = _editable_keys(approval)
    if not fields:
        return None

    payload = approval.get("payload") or {}
    edits: dict[str, Any] = {}
    with st.expander("Add or correct review details", expanded=False):
        st.caption("Optional. Use these fields only when the case needs extra review context.")
        for field in fields:
            current = payload.get(field)
            if field == "incident_ids":
                existing = (
                    ", ".join(current)
                    if isinstance(current, list)
                    else str(current or "")
                )
                value = st.text_input(
                    EDITABLE_FIELD_LABELS[field],
                    value=existing,
                    help=EDITABLE_FIELD_HELP[field],
                    key=f"edit-{approval['approval_id']}-{field}",
                )
                parsed: Any = [
                    incident.strip()
                    for incident in value.split(",")
                    if incident.strip()
                ]
                original: Any = current or []
            else:
                value = st.text_area(
                    EDITABLE_FIELD_LABELS[field],
                    value=str(current or ""),
                    help=EDITABLE_FIELD_HELP[field],
                    key=f"edit-{approval['approval_id']}-{field}",
                    height=80,
                )
                parsed = value.strip()
                original = current or ""
            if parsed != original:
                edits[field] = parsed
    return edits


def _action_summary(
    approval: dict[str, Any],
    decision: dict[str, Any],
) -> None:
    proposed_effect = decision.get("proposed_effect")
    if proposed_effect:
        st.info(proposed_effect)

    action_label = approval.get("action_type", "Review request").replace("_", " ").title()
    st.write("**Review type**", action_label)
    payload = approval.get("payload") or {}
    if payload.get("account_id"):
        st.write("**Account**", payload["account_id"])
    if payload.get("period"):
        st.write("**Affected period**", payload["period"])
    incident_ids = payload.get("incident_ids") or []
    if incident_ids:
        st.write("**Incidents**", ", ".join(incident_ids))
    claimed_amount = payload.get("claimed_amount")
    if claimed_amount is not None:
        st.write("**Customer-claimed credit**", claimed_amount)
    monthly_fee = payload.get("monthly_fee")
    if monthly_fee is not None:
        st.write("**Reported monthly fee**", monthly_fee)
    target_user = payload.get("target_user_email") or payload.get("reset_user_email")
    if target_user:
        st.write("**User to reset**", target_user)
    amount = payload.get("amount")
    if amount is not None:
        st.write("**Proposed amount**", amount)


def _recommendation_sections(text: str) -> list[tuple[str, str]]:
    labels = (
        "Recommended decision:",
        "Why:",
        "Verified evidence:",
        "Missing evidence:",
        "Proposed reviewer action:",
        "Customer outcome if approved/rejected:",
    )
    matches = []
    for label in labels:
        start = text.find(label)
        if start >= 0:
            matches.append((start, label))
    if not matches:
        return [("Recommendation", text)]
    matches.sort()
    sections = []
    for index, (start, label) in enumerate(matches):
        value_start = start + len(label)
        value_end = matches[index + 1][0] if index + 1 < len(matches) else len(text)
        sections.append((label.rstrip(":"), text[value_start:value_end].strip()))
    return sections


def _completed_decision(approval: dict[str, Any]) -> None:
    approved = approval["status"] == "approved"
    st.markdown("### Final decision")
    if approved:
        st.success("Approved — this case is read-only.")
    else:
        st.error("Rejected — this case is read-only.")

    left, right = st.columns([1, 1.35])
    with left:
        st.markdown("#### Decision record")
        st.write(
            "**Decision**",
            "Approved" if approved else "Rejected",
        )
        st.write("**Reviewer**", approval.get("reviewer_id") or "Unknown")
        st.write("**Reviewed at**", approval.get("updated_at") or "Unknown")
        st.write("**Revision**", approval["revision"])
        st.write("**Execution**", approval.get("execution_status", "not_started"))
        if approval.get("execution_status") == "completed":
            st.success("The approved action was simulated successfully.")
        elif approved:
            st.info("This action is approval-only and has no executable side effect.")

    with right:
        st.markdown("#### Reviewer rationale")
        rationale = (
            approval.get("decision_reason")
            or approval.get("reviewer_comment")
            or "No rationale was stored."
        )
        st.markdown(
            f'<div class="cato-card">{_escape(rationale)}</div>',
            unsafe_allow_html=True,
        )
        st.markdown("#### Final request details")
        _action_summary(approval, {})


def _tone(status: str) -> str:
    return {
        "pending": "warning",
        "approved": "success",
        "rejected": "danger",
        "failed": "danger",
    }.get(status, "primary")


def _escape(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("\n", "<br>")
    )


if __name__ == "__main__":
    render()
