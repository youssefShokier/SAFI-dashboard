"""KPI metric cards — glassmorphism style from brand template."""

import streamlit as st


def render_kpi_row(metrics: list[tuple[str, str, str | None, bool]]) -> None:
    """Render a row of glass KPI cards.

    Each metric: (label, value, delta, warm_accent).
    delta is optional; warm_accent uses warm gradient for the value.
    """
    cols = st.columns(len(metrics))
    for col, item in zip(cols, metrics):
        label, value = item[0], item[1]
        delta = item[2] if len(item) > 2 else None
        warm = item[3] if len(item) > 3 else False
        value_class = "safi-kpi-value warm" if warm else "safi-kpi-value"
        delta_html = ""
        if delta:
            delta_html = f'<div style="font-size:0.8rem;color:rgba(56,198,232,0.9);margin-top:4px;">{delta}</div>'
        with col:
            st.markdown(
                f"""
                <div class="safi-glass-card">
                    <div class="safi-kpi-label">{label}</div>
                    <div class="{value_class}">{value}</div>
                    {delta_html}
                </div>
                """,
                unsafe_allow_html=True,
            )
