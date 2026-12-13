from __future__ import annotations

import streamlit as st
import streamlit.components.v1 as components
from uuid import uuid4

from frontend.api_client import ApiClient
from frontend.components.messages import render_conversation, render_error
from frontend.theme import apply_theme, empty_chat, shell_header, status_pill

CUSTOMERS = {
    "Meridian Air — Nina Haddad": "demo-meridian",
    "Atlas Engineering — Sam Dubois": "demo-atlas",
    "Bluebird Retail — Priya Patel": "demo-bluebird",
    "Solstice Media — Grace Novak": "demo-solstice",
}
CONVERSATION_VERSION = "v2"


def render() -> None:
    apply_theme()

    with st.sidebar:
        st.markdown(
            '<div class="cato-sidebar-section-label">Customer account</div>',
            unsafe_allow_html=True,
        )
        identity = st.selectbox(
            "Selected customer",
            list(CUSTOMERS),
            key="customer_identity",
            label_visibility="collapsed",
        )
        token = CUSTOMERS[identity]
        client = ApiClient(customer_token=token)
        try:
            sessions = client.list_chat_sessions()
        except RuntimeError:
            sessions = []
        default_conversation_id = (
            f"customer-{token.removeprefix('demo-')}-{CONVERSATION_VERSION}"
        )
        current_id = st.session_state.get("customer_conversation_id")
        session_by_id = {
            session["conversation_id"]: session
            for session in sessions
        }
        token_changed = st.session_state.get("customer_conversation_token") != token
        if token_changed:
            current_id = (
                sessions[0]["conversation_id"]
                if sessions
                else default_conversation_id
            )
            st.session_state["customer_conversation_id"] = current_id
        elif current_id and (
            current_id == "customer-demo"
            or current_id.startswith("cleanup-")
            or current_id.startswith("ui-")
            or current_id.startswith("api-")
        ):
            st.session_state["customer_conversation_id"] = default_conversation_id
        st.session_state["customer_conversation_token"] = token
        conversation_id = st.session_state.get(
            "customer_conversation_id",
            default_conversation_id,
        )
        st.markdown(
            '<div class="cato-sidebar-section-label">Conversations</div>',
            unsafe_allow_html=True,
        )
        if st.button(
            "+ New chat",
            use_container_width=True,
            key=f"new-session-{token}",
            type="primary",
        ):
            st.session_state["customer_conversation_id"] = (
                f"customer-{token.removeprefix('demo-')}-"
                f"{CONVERSATION_VERSION}-{uuid4().hex[:8]}"
            )
            st.session_state.pop("customer_empty_scrolled", None)
            st.rerun()
        selected_id = conversation_id
        for session_id, session in session_by_id.items():
            title = str(session.get("title") or "New support conversation")
            label = (
                f"{'● ' if session_id == conversation_id else '○ '}"
                f"{title[:48]}"
            )
            if st.button(
                label,
                use_container_width=True,
                key=f"session-{token}-{session_id}",
                help=(
                    f"{session.get('message_count', 0)} messages · "
                    f"last action: {session.get('last_action') or 'none'}"
                ),
            ):
                selected_id = session_id
        if selected_id != conversation_id:
            st.session_state["customer_conversation_id"] = selected_id
            st.rerun()
        conversation_id = selected_id
        st.session_state["customer_conversation_id"] = conversation_id
        st.caption(
            f"{len(sessions)} saved session{'s' if len(sessions) != 1 else ''}. "
            "Identity and account scope are server-controlled."
        )
        st.divider()
        if st.button(
            "Delete all my chats",
            key=f"clear-all-sessions-{token}",
            use_container_width=True,
            help=(
                "Delete this customer's sessions, approvals, AI tickets, traces "
                "and checkpoints. Other customers and seeded support history remain."
            ),
        ):
            st.session_state["confirm_clear_my_sessions"] = token
        if st.session_state.get("confirm_clear_my_sessions") == token:
            st.warning(
                "This permanently deletes all generated activity for the selected "
                "customer."
            )
            cancel_all, confirm_all = st.columns(2)
            with cancel_all:
                if st.button("Cancel", key=f"cancel-all-{token}"):
                    st.session_state.pop("confirm_clear_my_sessions", None)
                    st.rerun()
            with confirm_all:
                if st.button(
                    "Delete all",
                    type="primary",
                    key=f"confirm-all-{token}",
                ):
                    try:
                        result = client.clear_my_sessions()
                        st.session_state.pop("confirm_clear_my_sessions", None)
                        st.session_state["customer_conversation_id"] = (
                            f"customer-{token.removeprefix('demo-')}-"
                            f"{CONVERSATION_VERSION}-{uuid4().hex[:8]}"
                        )
                        st.session_state.pop("customer_empty_scrolled", None)
                        st.success(
                            f"Deleted {result['deleted'].get('conversation_events', 0)} "
                            "chat events and "
                            f"{result['deleted'].get('ai_support_tickets', 0)} "
                            "generated tickets."
                        )
                        st.rerun()
                    except RuntimeError as error:
                        render_error(str(error))

    try:
        events = client.get_chat(conversation_id)
    except RuntimeError as error:
        render_error(str(error))
        return
    header_left, header_right = st.columns([4, 1])
    with header_left:
        shell_header(
            "Customer Support Chat",
            "Grounded technical support with live evidence and approval status.",
        )
    with header_right:
        st.markdown('<div class="cato-header-action">', unsafe_allow_html=True)
        if st.button(
            "Delete this chat",
            type="secondary",
            use_container_width=True,
            disabled=not events,
            help="Delete this conversation, requests, actions, traces and checkpoints.",
        ):
            st.session_state["confirm_clear_chat"] = conversation_id
        st.markdown("</div>", unsafe_allow_html=True)

    pending_clear = st.session_state.get("confirm_clear_chat")
    if pending_clear == conversation_id:
        st.warning(
            "This permanently deletes this conversation, its approvals, trace, "
            "actions, and graph checkpoints from the database."
        )
        cancel, confirm = st.columns(2)
        with cancel:
            if st.button("Cancel", use_container_width=True):
                st.session_state.pop("confirm_clear_chat", None)
                st.rerun()
        with confirm:
            if st.button(
                "Delete permanently",
                type="primary",
                use_container_width=True,
            ):
                try:
                    client.clear_chat(conversation_id)
                    st.session_state.pop("confirm_clear_chat", None)
                    st.success("Conversation and related records were deleted.")
                    st.rerun()
                except RuntimeError as error:
                    render_error(str(error))
    st.session_state.setdefault("customer_refresh", 0)
    if events:
        render_conversation(events)
    else:
        if not st.session_state.get("customer_empty_scrolled", False):
            components.html(
                """
                <script>
                const deadline = Date.now() + 1200;
                const reset = () => {
                  const doc = window.parent.document;
                  const main = doc.querySelector('[data-testid="stMainBlockContainer"]');
                  const scroller = main && main.parentElement;
                  if (scroller) scroller.scrollTop = 0;
                  if (Date.now() < deadline) window.requestAnimationFrame(reset);
                };
                reset();
                </script>
                """,
                height=0,
            )
            st.session_state["customer_empty_scrolled"] = True
        empty_chat()
        suggestions = (
            "Troubleshoot BGP flapping",
            "Check IPsec proposal error",
            "Fix Cato Client error 408",
        )
        suggestion_columns = st.columns(len(suggestions))
        for column, suggestion in zip(suggestion_columns, suggestions):
            with column:
                if st.button(suggestion, use_container_width=True):
                    st.session_state["suggested_prompt"] = suggestion
    pending = [
        event
        for event in events
        if event.get("event_type") == "response"
        and event.get("payload", {}).get("approval_status") == "pending"
    ]
    if pending:
        st.markdown(
            f'<div class="cato-card">{status_pill("Approval pending", "warning")}'
            f' <span class="cato-muted">You can continue asking unrelated technical questions.</span>'
            f"</div>",
            unsafe_allow_html=True,
        )

    prompt = st.chat_input(
        "Ask Cato Support a question, or describe the issue..."
    ) or st.session_state.pop("suggested_prompt", None)
    if prompt:
        st.session_state["customer_empty_scrolled"] = False
        with st.chat_message("user"):
            st.markdown(prompt)
        status = st.status("Cato Support is checking your context...", expanded=True)
        try:
            response = client.send_message(conversation_id, prompt)
            status.update(
                label="Answer ready",
                state="complete",
                expanded=False,
            )
            st.rerun()
        except RuntimeError as error:
            status.update(label="Could not retrieve an answer", state="error")
            render_error(str(error))

if __name__ == "__main__":
    render()
