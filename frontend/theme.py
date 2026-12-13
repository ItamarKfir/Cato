from __future__ import annotations

import streamlit as st

TOKENS = {
    "navy": "#081B2D",
    "navy_soft": "#14233E",
    "canvas": "#F5F7FA",
    "surface": "#FFFFFF",
    "surface_soft": "#F1F4F8",
    "primary": "#1677FF",
    "primary_dark": "#0D5DD7",
    "teal": "#00A8A6",
    "success": "#16865A",
    "warning": "#B56E08",
    "danger": "#CF3C4F",
    "border": "#E2E7EF",
    "muted": "#667085",
    "text": "#172033",
}


def apply_theme() -> None:
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        :root {{
          --cato-navy: {TOKENS["navy"]};
          --cato-navy-soft: {TOKENS["navy_soft"]};
          --cato-canvas: {TOKENS["canvas"]};
          --cato-surface: {TOKENS["surface"]};
          --cato-surface-soft: {TOKENS["surface_soft"]};
          --cato-primary: {TOKENS["primary"]};
          --cato-primary-dark: {TOKENS["primary_dark"]};
          --cato-teal: {TOKENS["teal"]};
          --cato-border: {TOKENS["border"]};
          --cato-muted: {TOKENS["muted"]};
          --cato-text: {TOKENS["text"]};
        }}

        html, body, [class*="css"], .stApp {{
          font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }}
        .stApp {{
          background: var(--cato-canvas);
          color: var(--cato-text);
        }}
        [data-testid="stAppViewContainer"] > .main {{
          background:
            radial-gradient(circle at 15% 0%, rgba(22, 119, 255, .07), transparent 24rem),
            var(--cato-canvas);
        }}
        [data-testid="stHeader"] {{
          background: rgba(247, 248, 252, .92);
          border-bottom: 1px solid var(--cato-border);
          backdrop-filter: blur(12px);
        }}
        [data-testid="stToolbar"] {{
          visibility: hidden;
        }}
        [data-testid="stExpandSidebarButton"] {{
          visibility: visible !important;
          position: fixed;
          top: .75rem;
          left: .75rem;
          z-index: 1000;
          color: var(--cato-navy) !important;
          background: rgba(255, 255, 255, .96) !important;
          border: 1px solid var(--cato-border) !important;
          border-radius: 9px !important;
          box-shadow: 0 4px 14px rgba(11, 24, 48, .12);
        }}
        button[aria-label="Collapse sidebar"] {{
          visibility: visible !important;
          position: fixed !important;
          top: .75rem !important;
          left: 14.6rem !important;
          z-index: 1001;
          color: #dce8f5 !important;
          background: rgba(255, 255, 255, .06) !important;
          border: 1px solid rgba(255, 255, 255, .1) !important;
          border-radius: 9px !important;
        }}
        [data-testid="stSidebar"] {{
          background:
            linear-gradient(180deg, #111827 0%, #171f2f 100%);
          border-right: 1px solid rgba(255, 255, 255, .08);
          min-width: 17rem;
        }}
        [data-testid="stSidebar"] > div:first-child {{
          padding-top: .65rem;
        }}
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] .stCaption,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] small {{
          color: #dce8f5 !important;
        }}
        [data-testid="stSidebar"] hr {{
          border-color: rgba(255, 255, 255, .12);
        }}
        [data-testid="stSidebar"] [data-baseweb="input"],
        [data-testid="stSidebar"] [data-baseweb="select"] > div {{
          color: #eef2f7 !important;
          background: #202938 !important;
          border-color: rgba(255, 255, 255, .14) !important;
          min-height: 2.5rem;
        }}
        [data-testid="stSidebar"] [data-baseweb="input"] input,
        [data-testid="stSidebar"] [data-baseweb="select"] input,
        [data-testid="stSidebar"] [data-baseweb="select"] span {{
          color: #eef2f7 !important;
          -webkit-text-fill-color: #eef2f7 !important;
        }}
        [data-testid="stSidebar"] [role="radiogroup"] > label {{
          background: transparent;
          border: 1px solid transparent;
          border-radius: 999px;
          min-height: 2.15rem;
          padding: .34rem .65rem;
          margin-bottom: .12rem;
          transition: background .16s ease, border-color .16s ease;
        }}
        [data-testid="stSidebar"] [role="radiogroup"] > label:hover {{
          background: rgba(255, 255, 255, .1);
        }}
        [data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) {{
          background: rgba(255, 255, 255, .1);
          border-color: rgba(255, 255, 255, .1);
          box-shadow: none;
        }}
        .cato-sidebar-section-label {{
          color: #9ca8b8 !important;
          font-size: .68rem;
          font-weight: 600;
          letter-spacing: .06em;
          text-transform: uppercase;
          margin: .65rem .15rem .25rem;
        }}
        .cato-workspace-label {{
          color: #9ca8b8;
          font-size: .66rem;
          font-weight: 600;
          letter-spacing: .06em;
          text-transform: uppercase;
          margin: .55rem .35rem .4rem;
        }}
        [data-testid="stSidebar"] [data-testid="stButton"]:has(
          button[aria-label="◉  Customer Chat"]
        ),
        [data-testid="stSidebar"] [data-testid="stButton"]:has(
          button[aria-label="▤  Escalation Board"]
        ) {{
          margin-bottom: .05rem;
        }}
        [data-testid="stSidebar"] [data-testid="stSelectbox"] {{
          margin-bottom: .45rem;
        }}
        [data-testid="stSidebar"] [data-testid="stSelectbox"] * {{
          background-color: #202938 !important;
          color: #eef2f7 !important;
          -webkit-text-fill-color: #eef2f7 !important;
        }}
        [data-testid="stSidebar"] [data-testid="stButton"] > button {{
          min-height: 2.3rem;
          border-radius: 9px;
          font-size: .86rem;
          color: #eef2f7 !important;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }}
        [data-testid="stSidebar"] button {{
          background: rgba(255, 255, 255, .045) !important;
          border: 1px solid transparent !important;
          color: #eef2f7 !important;
        }}
        [data-testid="stSidebar"] button:hover {{
          background: #2a3445 !important;
          border-color: #475569 !important;
          color: #ffffff !important;
        }}
        [data-testid="stSidebar"] button p,
        [data-testid="stSidebar"] button div,
        [data-testid="stSidebar"] button span {{
          max-width: 100%;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap !important;
        }}
        [data-testid="stSidebar"] [data-testid="stButton"] > button[kind="secondary"] {{
          justify-content: flex-start;
          text-align: left;
          border-color: transparent;
          color: #dce8f5 !important;
          background: transparent;
          padding: .52rem .72rem;
        }}
        [data-testid="stSidebar"] [data-testid="stButton"] > button[kind="secondary"]:hover {{
          border-color: rgba(101, 177, 255, .35);
          background: rgba(255, 255, 255, .08);
        }}
        [data-testid="stSidebar"] [data-testid="stButton"] > button[kind="primary"] {{
          justify-content: flex-start;
          border: 1px solid rgba(255, 255, 255, .12);
          background: rgba(255, 255, 255, .08);
          color: #ffffff !important;
        }}
        [data-testid="stSidebar"] [data-testid="stButton"] > button[kind="primary"]:hover {{
          background: rgba(255, 255, 255, .14);
        }}
        .block-container {{
          max-width: 1040px;
          padding-top: 5rem;
          padding-bottom: 7rem;
        }}
        .cato-hero {{
          display: flex;
          align-items: center;
          gap: 1rem;
          margin: 0 0 1.75rem;
          position: sticky;
          top: 3.5rem;
          z-index: 10;
          padding: .65rem 0 .8rem;
          background: rgba(245, 247, 250, .96);
          backdrop-filter: blur(10px);
        }}
        .cato-header-action {{
          padding-top: 1.15rem;
          position: sticky;
          top: 4.15rem;
          z-index: 11;
        }}
        .cato-header-action + div,
        .cato-header-action + div > div {{
          position: sticky;
          top: 4.15rem;
          z-index: 11;
        }}
        @media (max-width: 900px) {{
          .block-container {{
            padding-top: 4rem;
          }}
          .cato-header-action {{
            padding-top: .4rem;
          }}
        }}
        .cato-logo {{
          width: 44px;
          height: 44px;
          border-radius: 13px;
          display: grid;
          place-items: center;
          flex: 0 0 auto;
          color: white;
          font-weight: 700;
          font-size: 1.1rem;
          background: linear-gradient(145deg, #1677ff, #00a8a6);
          box-shadow: 0 9px 24px rgba(22, 119, 255, .24);
        }}
        .cato-kicker {{
          color: var(--cato-primary);
          font-size: .72rem;
          font-weight: 700;
          letter-spacing: .09em;
          text-transform: uppercase;
        }}
        .cato-title {{
          color: var(--cato-navy);
          font-size: clamp(1.45rem, 3vw, 2rem);
          line-height: 1.2;
          font-weight: 700;
          margin: .12rem 0 .3rem;
          letter-spacing: -.025em;
        }}
        .cato-muted {{
          color: var(--cato-muted);
          line-height: 1.55;
        }}
        .cato-card {{
          background: var(--cato-surface);
          border: 1px solid var(--cato-border);
          border-radius: 16px;
          padding: 1.1rem;
          box-shadow: 0 8px 28px rgba(11, 24, 48, .055);
          margin-bottom: 1rem;
        }}
        .cato-summary-grid {{
          display: grid;
          grid-template-columns: repeat(5, minmax(0, 1fr));
          gap: .7rem;
          margin: .8rem 0 1.15rem;
        }}
        .cato-summary-grid > div {{
          min-width: 0;
          background: white;
          border: 1px solid var(--cato-border);
          border-radius: 13px;
          padding: .8rem .9rem;
          box-shadow: 0 4px 16px rgba(11, 24, 48, .04);
        }}
        .cato-summary-grid span {{
          display: block;
          color: var(--cato-muted);
          font-size: .7rem;
          font-weight: 600;
          margin-bottom: .28rem;
          text-transform: uppercase;
          letter-spacing: .04em;
        }}
        .cato-summary-grid strong {{
          display: block;
          color: var(--cato-navy);
          font-size: .96rem;
          overflow-wrap: anywhere;
        }}
        @media (max-width: 900px) {{
          .cato-summary-grid {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
          }}
        }}
        .cato-empty {{
          text-align: center;
          padding: 3.2rem 1rem 2rem;
          max-width: 680px;
          margin: 0 auto 1rem;
        }}
        .cato-empty-icon {{
          width: 52px;
          height: 52px;
          display: grid;
          place-items: center;
          margin: 0 auto 1rem;
          border-radius: 16px;
          color: white;
          background: linear-gradient(145deg, #1677ff, #00a8a6);
          box-shadow: 0 12px 28px rgba(22, 119, 255, .2);
          font-size: 1.35rem;
        }}
        .cato-empty h2 {{
          color: var(--cato-navy);
          margin: 0 0 .55rem;
          letter-spacing: -.02em;
        }}
        .cato-empty p {{
          color: var(--cato-muted);
          margin: 0 auto;
          line-height: 1.65;
          max-width: 560px;
        }}
        .cato-sidebar-brand {{
          display: flex;
          align-items: center;
          gap: .7rem;
          margin-bottom: 1.8rem;
          padding: 0 .2rem;
        }}
        .cato-sidebar-brand strong {{
          color: white;
          font-size: .98rem;
        }}
        .cato-sidebar-brand span {{
          display: block;
          color: #91a6bd;
          font-size: .72rem;
          margin-top: .12rem;
        }}
        .cato-sidebar-logo {{
          width: 34px;
          height: 34px;
          border-radius: 10px;
          display: grid;
          place-items: center;
          color: white;
          font-weight: 700;
          background: linear-gradient(145deg, #1677ff, #00a8a6);
        }}
        [data-testid="stChatMessage"] {{
          background: transparent;
          border: 0;
          padding: .3rem 0;
          gap: .85rem;
        }}
        [data-testid="stChatMessage"] > div:first-child {{
          width: 34px;
          height: 34px;
          border-radius: 10px;
          overflow: hidden;
        }}
        [data-testid="stChatMessageContent"] {{
          background: white;
          border: 1px solid var(--cato-border);
          border-radius: 0 16px 16px 16px;
          padding: .95rem 1.1rem;
          box-shadow: 0 5px 18px rgba(11, 24, 48, .045);
          color: var(--cato-text);
        }}
        [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {{
          flex-direction: row-reverse;
        }}
        [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"])
          [data-testid="stChatMessageContent"] {{
          background: #eaf2ff;
          border-color: #c9dcfb;
          border-radius: 16px 0 16px 16px;
        }}
        [data-testid="stChatInput"] {{
          border: 1px solid #cad3df;
          border-radius: 16px;
          background: white;
          box-shadow: 0 12px 35px rgba(11, 24, 48, .12);
        }}
        [data-testid="stChatInput"] textarea {{
          color: var(--cato-text) !important;
          font-size: .96rem;
        }}
        [data-testid="stChatInput"] textarea::placeholder {{
          color: #8993a3 !important;
        }}
        .stButton > button {{
          border-radius: 999px;
          min-height: 2.5rem;
          padding: .48rem 1rem;
          font-weight: 600;
          border: 1px solid var(--cato-border);
          color: var(--cato-text);
          background: white;
        }}
        .stButton > button:hover {{
          border-color: #9dbff4;
          color: var(--cato-primary-dark);
          background: #f4f8ff;
        }}
        .stButton > button[kind="primary"] {{
          color: white !important;
          background: var(--cato-primary);
          border-color: var(--cato-primary);
        }}
        [data-testid="stRadio"] [role="radiogroup"] {{
          width: fit-content;
          display: inline-flex;
          gap: .2rem;
          padding: .25rem;
          border: 1px solid var(--cato-border);
          border-radius: 999px;
          background: #edf1f6;
        }}
        [data-testid="stRadio"] [role="radiogroup"] > label {{
          min-height: 2.1rem;
          padding: .35rem .8rem;
          margin: 0;
          border: 1px solid transparent;
          border-radius: 999px;
          color: var(--cato-muted);
          transition: background .16s ease, color .16s ease, box-shadow .16s ease;
        }}
        [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) {{
          color: var(--cato-navy);
          background: white;
          border-color: rgba(22, 119, 255, .14);
          box-shadow: 0 2px 8px rgba(11, 24, 48, .08);
        }}
        [data-testid="stRadio"] [role="radiogroup"] input {{
          position: absolute;
          width: 1px;
          height: 1px;
          opacity: 0;
          pointer-events: none;
        }}
        [data-testid="stRadioOption"] > div > div:first-child {{
          display: none;
        }}
        [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) {{
          color: var(--cato-primary-dark);
          font-weight: 700;
        }}
        [data-baseweb="select"] > div,
        [data-baseweb="input"] > div {{
          border-radius: 12px;
        }}
        div[data-testid="stSelectbox"] > label,
        div[data-testid="stTextInput"] > label,
        div[data-testid="stTextArea"] > label {{
          color: var(--cato-text);
          font-weight: 600;
        }}
        [data-testid="stExpander"] {{
          border-color: var(--cato-border);
          border-radius: 12px;
          background: #fbfcfe;
        }}
        [data-testid="stMetric"] {{
          background: var(--cato-surface-soft);
          border: 1px solid var(--cato-border);
          border-radius: 12px;
          padding: .75rem 1rem;
        }}
        div[data-testid="stAlert"] {{
          border-radius: 12px;
          color: var(--cato-text);
        }}
        code {{
          color: #0d5dd7;
          background: #edf4ff;
          border-radius: 5px;
          padding: .08rem .3rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def shell_header(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="cato-hero">
          <div class="cato-logo">C</div>
          <div>
            <div class="cato-kicker">Cato Networks · AI support workspace</div>
            <div class="cato-title">{title}</div>
            <div class="cato-muted">{subtitle}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def sidebar_brand() -> None:
    st.markdown(
        """
        <div class="cato-sidebar-brand">
          <div class="cato-sidebar-logo">C</div>
          <div><strong>Cato Support</strong><span>AI-assisted engineering</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def empty_chat() -> None:
    st.markdown(
        """
        <div class="cato-empty">
          <div class="cato-empty-icon">✦</div>
          <h2>How can I help with your Cato network?</h2>
          <p>Ask a product question, troubleshoot site connectivity, or start a policy-gated
          support action. Answers include verified knowledge, telemetry and review status.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_pill(label: str, tone: str = "primary") -> str:
    color = TOKENS.get(tone, TOKENS["primary"])
    return (
        f'<span style="display:inline-flex;align-items:center;background:{color};'
        f'color:#ffffff;padding:.24rem .62rem;border-radius:999px;'
        f'font-size:.72rem;font-weight:700;line-height:1;letter-spacing:.01em;">'
        f'{label}</span>'
    )
