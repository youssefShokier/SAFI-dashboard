"""Plotly chart components."""

from collections import Counter

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

SAFI_COLORS = ["#F4845F", "#F26B9A", "#9B59D0", "#7B4FBF", "#5060C8", "#38C6E8"]


def _empty_fig(title: str) -> go.Figure:
    fig = go.Figure()
    fig.update_layout(
        title=title,
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=350,
        annotations=[{"text": "No data", "xref": "paper", "yref": "paper", "x": 0.5, "y": 0.5, "showarrow": False}],
    )
    return fig


def _base_layout(fig: go.Figure, title: str, height: int = 350) -> go.Figure:
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(family="Rajdhani, sans-serif", size=16, color="#E8E0FF"),
        ),
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=20, r=20, t=50, b=20),
        font=dict(family="Rajdhani, sans-serif", color="#E8E0FF"),
        xaxis=dict(gridcolor="rgba(123,79,191,0.15)", zerolinecolor="rgba(123,79,191,0.2)"),
        yaxis=dict(gridcolor="rgba(123,79,191,0.15)", zerolinecolor="rgba(123,79,191,0.2)"),
        legend=dict(font=dict(color="#E8E0FF")),
    )
    return fig


def chart_applications_over_time(df: pd.DataFrame) -> go.Figure:
    if df.empty or "applied_at" not in df.columns:
        return _empty_fig("Applications Over Time")
    ts = df.copy()
    ts["applied_at"] = pd.to_datetime(ts["applied_at"], errors="coerce", utc=True)
    ts = ts.dropna(subset=["applied_at"])
    daily = ts.groupby(ts["applied_at"].dt.date).size().reset_index(name="count")
    daily.columns = ["date", "count"]
    fig = px.line(daily, x="date", y="count", markers=True, color_discrete_sequence=[SAFI_COLORS[0]])
    return _base_layout(fig, "Applications Over Time")


def chart_role_distribution(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _empty_fig("Role Distribution")
    counts = df["role"].value_counts().reset_index()
    counts.columns = ["role", "count"]
    fig = px.pie(counts, names="role", values="count", color_discrete_sequence=SAFI_COLORS)
    return _base_layout(fig, "Applications by Role")


def chart_work_type(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _empty_fig("Work Type")
    counts = df["work_type"].replace("", "unknown").value_counts().reset_index()
    counts.columns = ["work_type", "count"]
    fig = px.bar(counts, x="work_type", y="count", color="work_type", color_discrete_sequence=SAFI_COLORS)
    return _base_layout(fig, "Work Type Breakdown")


def chart_universities(df: pd.DataFrame, top_n: int = 10) -> go.Figure:
    if df.empty:
        return _empty_fig("Top Universities")
    counts = df["university"].replace("", "Unknown").value_counts().head(top_n).reset_index()
    counts.columns = ["university", "count"]
    fig = px.bar(counts, y="university", x="count", orientation="h", color_discrete_sequence=[SAFI_COLORS[4]])
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    return _base_layout(fig, f"Top {top_n} Universities")


def chart_majors(df: pd.DataFrame, top_n: int = 10) -> go.Figure:
    if df.empty:
        return _empty_fig("Faculty / Major")
    counts = df["major"].replace("", "Unknown").value_counts().head(top_n).reset_index()
    counts.columns = ["major", "count"]
    fig = px.bar(counts, x="major", y="count", color_discrete_sequence=[SAFI_COLORS[2]])
    fig.update_layout(xaxis_tickangle=-35)
    return _base_layout(fig, "Faculty / Major Distribution")


def chart_gpa_histogram(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _empty_fig("GPA Distribution")
    gpa = df["gpa"].dropna()
    if gpa.empty:
        return _empty_fig("GPA Distribution")
    fig = px.histogram(gpa, nbins=15, color_discrete_sequence=[SAFI_COLORS[1]])
    return _base_layout(fig, "GPA Distribution")


def chart_skills_frequency(df: pd.DataFrame, top_n: int = 15) -> go.Figure:
    if df.empty:
        return _empty_fig("Top Skills")
    counter: Counter = Counter()
    for skills in df["technical_skills"].fillna(""):
        for skill in str(skills).split(","):
            skill = skill.strip()
            if skill:
                counter[skill] += 1
    if not counter:
        return _empty_fig("Top Skills")
    top = counter.most_common(top_n)
    skills_df = pd.DataFrame(top, columns=["skill", "count"])
    fig = px.bar(skills_df, x="count", y="skill", orientation="h", color_discrete_sequence=[SAFI_COLORS[5]])
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    return _base_layout(fig, "Top Technical Skills")


def chart_cities(df: pd.DataFrame, top_n: int = 10) -> go.Figure:
    if df.empty:
        return _empty_fig("City Distribution")
    counts = df["city"].replace("", "Unknown").value_counts().head(top_n).reset_index()
    counts.columns = ["city", "count"]
    fig = px.bar(counts, x="city", y="count", color_discrete_sequence=[SAFI_COLORS[3]])
    fig.update_layout(xaxis_tickangle=-25)
    return _base_layout(fig, "City Distribution")


def chart_gender(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _empty_fig("Gender Breakdown")
    counts = df["gender"].replace("", "unknown").value_counts().reset_index()
    counts.columns = ["gender", "count"]
    fig = px.pie(counts, names="gender", values="count", color_discrete_sequence=SAFI_COLORS)
    return _base_layout(fig, "Gender Breakdown")


def chart_graduation_year(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _empty_fig("Graduation Year")
    counts = df["graduation_year"].replace("", "Unknown").value_counts().sort_index().reset_index()
    counts.columns = ["graduation_year", "count"]
    fig = px.bar(counts, x="graduation_year", y="count", color_discrete_sequence=[SAFI_COLORS[0]])
    return _base_layout(fig, "Graduation Year Distribution")
