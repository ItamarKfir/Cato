from __future__ import annotations

import streamlit as st

from frontend.theme import apply_theme, sidebar_brand
from frontend.views.customer_chat import render as render_customer
from frontend.views.escalation_board import render as render_reviewer

st.set_page_config(
    page_title="Cato AI Support Demo",
    page_icon="C",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_theme()

with st.sidebar:
    sidebar_brand()
    st.markdown(
        '<div class="cato-workspace-label">Workspace</div>',
        unsafe_allow_html=True,
    )
    selected_page = st.session_state.get("workspace_page", "Customer Chat")
    customer_selected = selected_page == "Customer Chat"
    reviewer_selected = selected_page == "Escalation Board"
    if st.button(
        "◉  Customer Chat",
        use_container_width=True,
        type="primary" if customer_selected else "secondary",
        key="workspace-customer-chat",
    ):
        st.session_state["workspace_page"] = "Customer Chat"
        st.rerun()
    if st.button(
        "▤  Escalation Board",
        use_container_width=True,
        type="primary" if reviewer_selected else "secondary",
        key="workspace-escalation-board",
    ):
        st.session_state["workspace_page"] = "Escalation Board"
        st.rerun()
    page = selected_page

if page == "Customer Chat":
    render_customer()
else:
    render_reviewer()
