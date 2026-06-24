"""SAFI Intelligence brand theme — aligned with template.docx style guide."""

import streamlit as st

# Brand palette (template: Brand Palette + Application Contexts)
BRAND = {
    "bg": "#000000",
    "bg_secondary": "#0A0A0F",
    "bg_card": "rgba(123, 79, 191, 0.08)",
    "border": "rgba(123, 79, 191, 0.28)",
    "label": "#9B59D0",
    "text": "#E8E0FF",
    "text_muted": "rgba(232, 224, 255, 0.55)",
    "warm_start": "#F4845F",
    "warm_mid": "#F26B9A",
    "cool_mid": "#7B4FBF",
    "cool_end": "#38C6E8",
    "accent_cyan": "#38C6E8",
    "accent_pink": "#F26B9A",
    "accent_orange": "#F4845F",
    "gradient_full": "linear-gradient(135deg, #F4845F, #F26B9A, #7B4FBF, #38C6E8)",
    "gradient_warm": "linear-gradient(135deg, #F4845F, #F26B9A)",
    "gradient_cool": "linear-gradient(135deg, #7B4FBF, #38C6E8)",
}


def apply_theme() -> None:
    b = BRAND
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Rajdhani:wght@400;500;600;700&family=Space+Mono&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Rajdhani', sans-serif;
            color: {b["text"]};
        }}

        .stApp {{
            background: {b["bg"]};
        }}

        .main .block-container {{
            padding-top: 1.25rem;
            max-width: 1440px;
        }}

        /* ── Typography (Type System) ── */
        .safi-section-tag {{
            font-family: 'Space Mono', monospace;
            font-size: 0.65rem;
            letter-spacing: 0.25em;
            text-transform: uppercase;
            color: {b["label"]};
            margin-bottom: 0.35rem;
        }}

        .safi-title {{
            font-family: 'Cinzel', serif;
            font-size: 2.25rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            background: {b["gradient_full"]};
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.2rem;
            line-height: 1.2;
        }}

        .safi-subtitle {{
            font-family: 'Rajdhani', sans-serif;
            color: {b["text_muted"]};
            font-size: 1.05rem;
            font-weight: 400;
            margin-bottom: 1.5rem;
            letter-spacing: 0.04em;
        }}

        .safi-section-label {{
            font-family: 'Space Mono', monospace;
            font-size: 0.7rem;
            letter-spacing: 0.2em;
            text-transform: uppercase;
            color: {b["label"]};
            margin: 1.5rem 0 0.75rem 0;
            padding-bottom: 0.5rem;
            border-bottom: 1px solid {b["border"]};
        }}

        /* ── Glass cards (Glassmorphism context) ── */
        .safi-glass-card {{
            background: {b["bg_card"]};
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid {b["border"]};
            border-radius: 12px;
            padding: 1rem 1.15rem;
            margin-bottom: 0.5rem;
        }}

        .safi-kpi-label {{
            font-family: 'Space Mono', monospace;
            font-size: 0.62rem;
            letter-spacing: 0.18em;
            text-transform: uppercase;
            color: {b["text_muted"]};
            margin-bottom: 0.35rem;
        }}

        .safi-kpi-value {{
            font-family: 'Rajdhani', sans-serif;
            font-size: 1.85rem;
            font-weight: 700;
            background: {b["gradient_cool"]};
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            line-height: 1.1;
        }}

        .safi-kpi-value.warm {{
            background: {b["gradient_warm"]};
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}

        /* ── Streamlit metrics override ── */
        div[data-testid="stMetric"] {{
            background: {b["bg_card"]};
            backdrop-filter: blur(12px);
            border: 1px solid {b["border"]};
            border-radius: 12px;
            padding: 12px 16px;
        }}

        div[data-testid="stMetric"] label {{
            font-family: 'Space Mono', monospace !important;
            font-size: 0.62rem !important;
            letter-spacing: 0.15em !important;
            text-transform: uppercase !important;
            color: {b["text_muted"]} !important;
        }}

        div[data-testid="stMetric"] [data-testid="stMetricValue"] {{
            font-family: 'Rajdhani', sans-serif !important;
            background: {b["gradient_cool"]};
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 700 !important;
        }}

        /* ── Chart containers ── */
        div[data-testid="stPlotlyChart"] {{
            background: {b["bg_card"]};
            backdrop-filter: blur(8px);
            border: 1px solid {b["border"]};
            border-radius: 12px;
            padding: 0.5rem;
        }}

        /* ── Sidebar ── */
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #0D0B14 0%, {b["bg"]} 100%);
            border-right: 1px solid {b["border"]};
        }}

        [data-testid="stSidebar"] .stMarkdown h3 {{
            font-family: 'Cinzel', serif;
            letter-spacing: 0.06em;
            background: {b["gradient_full"]};
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}

        /* ── Tabs ── */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 6px;
            background: transparent;
        }}

        .stTabs [data-baseweb="tab"] {{
            font-family: 'Space Mono', monospace;
            font-size: 0.7rem;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            border-radius: 8px;
            padding: 8px 14px;
            color: {b["text_muted"]};
            background: {b["bg_card"]};
            border: 1px solid transparent;
        }}

        .stTabs [aria-selected="true"] {{
            background: {b["gradient_cool"]} !important;
            color: white !important;
            border-color: transparent !important;
        }}

        /* ── Expanders ── */
        .streamlit-expanderHeader {{
            font-family: 'Rajdhani', sans-serif;
            font-weight: 600;
            letter-spacing: 0.06em;
        }}

        details[data-testid="stExpander"] {{
            background: {b["bg_card"]};
            border: 1px solid {b["border"]};
            border-radius: 12px;
        }}

        /* ── Buttons (Components UI) ── */
        .stButton > button[kind="primary"] {{
            background: {b["gradient_full"]};
            border: none;
            border-radius: 8px;
            font-family: 'Rajdhani', sans-serif;
            font-weight: 600;
            letter-spacing: 0.1em;
            text-transform: uppercase;
            color: white;
        }}

        .stButton > button[kind="secondary"] {{
            background: transparent;
            border: 1px solid {b["cool_mid"]};
            border-radius: 8px;
            color: {b["label"]};
            font-family: 'Rajdhani', sans-serif;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }}

        /* ── Inputs ── */
        .stTextInput input, .stMultiSelect, .stSelectbox, .stDateInput {{
            border-radius: 8px;
        }}

        /* ── Badges ── */
        .safi-badge {{
            display: inline-block;
            font-family: 'Space Mono', monospace;
            font-size: 0.6rem;
            letter-spacing: 0.15em;
            text-transform: uppercase;
            padding: 3px 10px;
            border-radius: 999px;
            border: 1px solid;
            margin-right: 6px;
        }}

        .safi-badge.purple {{ color: #9B59D0; border-color: #9B59D0; background: rgba(155,89,208,0.1); }}
        .safi-badge.cyan {{ color: #38C6E8; border-color: #38C6E8; background: rgba(56,198,232,0.1); }}
        .safi-badge.pink {{ color: #F26B9A; border-color: #F26B9A; background: rgba(242,107,154,0.1); }}
        .safi-badge.orange {{ color: #F4845F; border-color: #F4845F; background: rgba(244,132,95,0.1); }}

        /* ── Brand voice footer ── */
        .safi-brand-voice {{
            background: {b["bg_card"]};
            border: 1px solid {b["border"]};
            border-radius: 12px;
            padding: 1rem 1.25rem;
            margin-top: 2rem;
            font-size: 0.85rem;
            color: {b["text_muted"]};
        }}

        .safi-brand-voice strong {{
            font-family: 'Space Mono', monospace;
            font-size: 0.65rem;
            letter-spacing: 0.2em;
            color: {b["label"]};
            display: block;
            margin-bottom: 0.5rem;
        }}

        .score-ring {{
            text-align: center;
            padding: 1rem;
        }}

        .score-value {{
            font-size: 3rem;
            font-weight: 700;
            background: {b["gradient_full"]};
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}

        hr {{
            border-color: {b["border"]} !important;
            margin: 1.5rem 0 !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def section_tag(text: str) -> None:
    st.markdown(f'<div class="safi-section-tag">{text}</div>', unsafe_allow_html=True)


def page_header(title: str, subtitle: str = "", tag: str = "") -> None:
    if tag:
        section_tag(tag)
    st.markdown(f'<div class="safi-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="safi-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def section_label(text: str) -> None:
    st.markdown(f'<div class="safi-section-label">{text}</div>', unsafe_allow_html=True)


def brand_footer() -> None:
    st.markdown(
        """
        <div class="safi-brand-voice">
            <strong>Brand Voice</strong>
            Visionary · Precise · Mythic · Futuristic — Ancient wisdom, modern tech
        </div>
        """,
        unsafe_allow_html=True,
    )
