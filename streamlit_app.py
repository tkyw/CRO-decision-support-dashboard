from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
GENERATED_DIR = DATA_DIR / "generated"
BUILD_SCRIPT = PROJECT_ROOT / "scripts" / "build_ocbc_credit_risk_data.py"

st.set_page_config(
    page_title="Credit Risk Portfolio Command Center",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)


CUSTOM_CSS = """
<style>
:root {
    --ocbc-red: #e31b23;
    --ocbc-red-dark: #b5121b;
    --ink: #171717;
    --charcoal: #2b2f33;
    --panel: #ffffff;
    --panel-soft: #f6f7f8;
    --paper: #ffffff;
    --paper-soft: #fafafa;
    --muted: #667085;
    --line: #d9dde3;
    --line-soft: #edf0f3;
    --amber: #b7791f;
    --red: #d92d20;
    --green: #047857;
    --blue: #1d4ed8;
}

[data-testid="stAppViewContainer"] {
    background:
        #f6f7f8;
    color: var(--ink);
}

[data-testid="stHeader"] {
    background: rgba(255,255,255,.92);
    border-bottom: 1px solid var(--line-soft);
}
[data-testid="stSidebar"] {
    background: #ffffff;
    border-right: 1px solid var(--line);
    box-shadow: 8px 0 28px rgba(16,24,40,.06);
}
[data-testid="stSidebar"] * { color: var(--ink); }

.block-container {
    padding-top: 2rem;
    padding-bottom: 4rem;
    max-width: 1500px;
}

h1, h2, h3 {
    color: var(--ink) !important;
    letter-spacing: -0.035em;
}

h1 {
    font-size: 3.9rem !important;
    line-height: 0.95 !important;
    font-weight: 820 !important;
    max-width: 1120px;
}

h2 {
    font-size: 2.2rem !important;
    margin-top: 1.4rem !important;
    border-top: 1px solid var(--line);
    padding-top: 1.4rem;
}

h3 { font-size: 1.25rem !important; }

p, li, .stMarkdown, label, div {
    font-family: ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

.story-kicker {
    display: inline-block;
    padding: .38rem .72rem;
    border-left: 5px solid var(--ocbc-red);
    border-top: 1px solid var(--line);
    border-right: 1px solid var(--line);
    border-bottom: 1px solid var(--line);
    border-radius: 0;
    color: var(--ocbc-red-dark);
    background: #ffffff;
    text-transform: uppercase;
    letter-spacing: .16em;
    font-size: .72rem;
    font-weight: 850;
    margin-bottom: 1rem;
}

.hero-panel {
    position: relative;
    overflow: hidden;
    border: 1px solid var(--line);
    border-top: 6px solid var(--ocbc-red);
    border-radius: 0;
    padding: 2rem 2rem 2.2rem 2rem;
    background: #ffffff;
    box-shadow: 0 12px 30px rgba(16,24,40,.08);
}

.hero-panel:after {
    content: "CRO\A OFFICE";
    white-space: pre;
    position: absolute;
    right: -1rem;
    bottom: -1.3rem;
    font-weight: 900;
    line-height: .78;
    letter-spacing: -0.08em;
    color: rgba(227,27,35,.055);
    font-size: 8rem;
    pointer-events: none;
}

.subtle {
    color: var(--muted);
    font-size: 1rem;
    line-height: 1.58;
}

.memo-card, .metric-card, .insight-card, .data-card {
    border: 1px solid var(--line);
    border-radius: 0;
    background: #ffffff;
    box-shadow: 0 14px 34px rgba(16,24,40,.08);
}

.memo-card {
    padding: 1.25rem 1.4rem;
    min-height: 160px;
}

.memo-card .label, .metric-card .label, .data-card .label {
    color: var(--ocbc-red-dark);
    text-transform: uppercase;
    letter-spacing: .12em;
    font-size: .72rem;
    font-weight: 850;
    margin-bottom: .45rem;
}

.memo-card .headline {
    color: var(--ink);
    font-size: 1.25rem;
    line-height: 1.2;
    font-weight: 790;
    margin-bottom: .6rem;
}

.memo-card .body, .data-card .body {
    color: var(--muted);
    font-size: .96rem;
    line-height: 1.5;
}

.metric-card {
    padding: 1.05rem 1.15rem;
    min-height: 132px;
}

.metric-card .value {
    color: var(--ink);
    font-size: 2.05rem;
    font-weight: 850;
    letter-spacing: -0.055em;
    line-height: 1.05;
}

.metric-card .delta {
    margin-top: .45rem;
    color: var(--muted);
    font-size: .9rem;
}

.delta.bad { color: var(--red); }
.delta.good { color: var(--green); }
.delta.watch { color: var(--amber); }

.section-note {
    color: #475467;
    padding: 0;
    background: transparent;
    border: 0;
    margin: .35rem 0 1.15rem 0;
    line-height: 1.55;
}

.stPlotlyChart {
    border: 1px solid var(--line);
    border-radius: 0;
    background: #ffffff;
    padding: .65rem;
    box-shadow: 0 10px 28px rgba(16,24,40,.06);
}

[data-testid="stDataFrame"] {
    border: 1px solid var(--line);
    border-radius: 0;
    overflow: hidden;
    box-shadow: 0 10px 28px rgba(16,24,40,.05);
}




.footer-signature {
    margin-top: 3rem;
    padding-top: 1rem;
    border-top: 1px solid var(--line);
    color: #667085;
    font-size: .78rem;
    text-align: right;
}
.footer-signature a { color: var(--ocbc-red-dark) !important; text-decoration: none; }

button[kind="primary"] { border-radius: 0 !important; background: var(--ocbc-red) !important; border-color: var(--ocbc-red) !important; }
</style>
"""

PLOT_TEMPLATE = "plotly_white"
COLOR_MAP = {
    "Base": "#1d4ed8",
    "Downside": "#b7791f",
    "Stress": "#e31b23",
    "Mortgage": "#1d4ed8",
    "SME Loan": "#b7791f",
    "Personal Loan": "#525252",
    "Credit Card": "#e31b23",
    "Hire Purchase": "#047857",
    "Stage 1": "#047857",
    "Stage 2": "#b7791f",
    "Stage 3": "#e31b23",
    "Low": "#047857",
    "Medium": "#1d4ed8",
    "High": "#b7791f",
    "Watchlist": "#e31b23",
}


def ensure_generated_data() -> None:
    required = [
        GENERATED_DIR / "monthly_macro_proxy.csv",
        GENERATED_DIR / "portfolio_loan_level_sample.csv",
        GENERATED_DIR / "monthly_portfolio_kpis.csv",
        GENERATED_DIR / "segment_risk_alerts.csv",
        GENERATED_DIR / "forecast_scenarios.csv",
    ]
    if all(path.exists() for path in required):
        return
    if not BUILD_SCRIPT.exists():
        st.error("Generated data is missing and the build script cannot be found.")
        st.stop()
    with st.spinner("Generating portfolio simulation data for first run..."):
        subprocess.run(
            [sys.executable, str(BUILD_SCRIPT), "--loans-per-month", "1200"],
            cwd=str(PROJECT_ROOT),
            check=True,
        )


@st.cache_data(show_spinner=False)
def load_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    ensure_generated_data()
    monthly = pd.read_csv(GENERATED_DIR / "monthly_portfolio_kpis.csv", parse_dates=["as_of_month"])
    portfolio = pd.read_csv(GENERATED_DIR / "portfolio_loan_level_sample.csv", parse_dates=["as_of_month"])
    alerts = pd.read_csv(GENERATED_DIR / "segment_risk_alerts.csv", parse_dates=["as_of_month"])
    forecast = pd.read_csv(GENERATED_DIR / "forecast_scenarios.csv", parse_dates=["forecast_month"])
    macro = pd.read_csv(GENERATED_DIR / "monthly_macro_proxy.csv", parse_dates=["as_of_month"])
    sources = pd.read_csv(DATA_DIR / "real_source_registry.csv")
    return monthly, portfolio, alerts, forecast, macro, sources


def fmt_myr(value: float) -> str:
    if abs(value) >= 1_000_000_000:
        return f"RM{value / 1_000_000_000:.2f}b"
    if abs(value) >= 1_000_000:
        return f"RM{value / 1_000_000:.1f}m"
    if abs(value) >= 1_000:
        return f"RM{value / 1_000:.1f}k"
    return f"RM{value:,.0f}"


def fmt_pct(value: float, decimals: int = 2) -> str:
    return f"{value:.{decimals}f}%"


def card(label: str, value: str, delta: str = "", delta_class: str = "") -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="label">{label}</div>
            <div class="value">{value}</div>
            <div class="delta {delta_class}">{delta}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def memo(label: str, headline: str, body: str) -> None:
    st.markdown(
        f"""
        <div class="memo-card">
            <div class="label">{label}</div>
            <div class="headline">{headline}</div>
            <div class="body">{body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_fig(fig: go.Figure, height: int = 380) -> go.Figure:
    fig.update_layout(
        template=PLOT_TEMPLATE,
        height=height,
        margin=dict(l=20, r=20, t=54, b=28),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,1)",
        font=dict(color="#171717"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#d9dde3", font_color="#171717", font_size=13),
    )
    fig.update_xaxes(gridcolor="rgba(23,23,23,.08)", zerolinecolor="rgba(23,23,23,.16)", linecolor="#d9dde3")
    fig.update_yaxes(gridcolor="rgba(23,23,23,.08)", zerolinecolor="rgba(23,23,23,.16)", linecolor="#d9dde3")
    return fig


def make_filtered(portfolio: pd.DataFrame, products: list[str], segments: list[str], regions: list[str]) -> pd.DataFrame:
    filtered = portfolio[
        portfolio["product_type"].isin(products)
        & portfolio["customer_segment"].isin(segments)
        & portfolio["region"].isin(regions)
    ].copy()
    return filtered


def aggregate_filtered_monthly(filtered: pd.DataFrame) -> pd.DataFrame:
    out = filtered.groupby("as_of_month").agg(
        total_exposure_myr=("ead_myr", "sum"),
        npl_amount_myr=("npl_amount_myr", "sum"),
        provision_myr=("provision_myr", "sum"),
        ecl_12m_myr=("ecl_12m_myr", "sum"),
        average_pd_12m=("pd_12m", "mean"),
        average_lgd=("lgd", "mean"),
        loan_count=("loan_id", "count"),
    ).reset_index()
    out["npl_ratio_pct"] = out["npl_amount_myr"] / out["total_exposure_myr"] * 100
    out["provision_ratio_pct"] = out["provision_myr"] / out["total_exposure_myr"] * 100
    out["coverage_ratio_pct"] = np.where(out["npl_amount_myr"] > 0, out["provision_myr"] / out["npl_amount_myr"] * 100, np.nan)
    out["npl_ratio_mom_change_bps"] = out["npl_ratio_pct"].diff() * 100
    out["provision_mom_change_myr"] = out["provision_myr"].diff()
    return out


def plot_npl_and_provision(monthly: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=monthly["as_of_month"],
            y=monthly["npl_ratio_pct"],
            name="NPL ratio",
            mode="lines+markers",
            line=dict(color="#e31b23", width=3),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=monthly["as_of_month"],
            y=monthly["provision_ratio_pct"],
            name="Provision ratio",
            mode="lines+markers",
            line=dict(color="#b7791f", width=3),
        )
    )
    fig.add_hline(y=2.5, line_dash="dash", line_color="#e31b23", annotation_text="NPL appetite 2.5%")
    fig.update_layout(title="Asset quality and provisioning trend", yaxis_title="Ratio (%)")
    return style_fig(fig, 420)


def plot_product_risk(filtered: pd.DataFrame, selected_month: pd.Timestamp) -> go.Figure:
    month_df = filtered[filtered["as_of_month"] == selected_month]
    agg = month_df.groupby("product_type").agg(
        exposure=("ead_myr", "sum"),
        npl=("npl_amount_myr", "sum"),
        provision=("provision_myr", "sum"),
        pd=("pd_12m", "mean"),
    ).reset_index()
    agg["npl_ratio_pct"] = agg["npl"] / agg["exposure"] * 100
    agg["provision_ratio_pct"] = agg["provision"] / agg["exposure"] * 100
    fig = px.scatter(
        agg,
        x="npl_ratio_pct",
        y="provision_ratio_pct",
        size="exposure",
        color="product_type",
        color_discrete_map=COLOR_MAP,
        hover_data={"exposure": ":,.0f", "pd": ":.2%"},
        labels={
            "npl_ratio_pct": "NPL ratio (%)",
            "provision_ratio_pct": "Provision ratio (%)",
            "product_type": "Product",
        },
        title="Product risk map: where exposure meets deterioration",
    )
    fig.add_vline(x=2.5, line_dash="dash", line_color="#e31b23")
    return style_fig(fig, 430)


def plot_stage_mix(filtered: pd.DataFrame, selected_month: pd.Timestamp) -> go.Figure:
    month_df = filtered[filtered["as_of_month"] == selected_month]
    agg = month_df.groupby(["product_type", "ifrs9_stage"]).agg(exposure=("ead_myr", "sum")).reset_index()
    fig = px.bar(
        agg,
        x="product_type",
        y="exposure",
        color="ifrs9_stage",
        color_discrete_map=COLOR_MAP,
        title="IFRS 9 stage mix by product",
        labels={"exposure": "Exposure (MYR)", "product_type": "Product", "ifrs9_stage": "Stage"},
    )
    fig.update_layout(barmode="stack")
    return style_fig(fig, 420)


def plot_forecast(forecast: pd.DataFrame) -> go.Figure:
    fig = px.line(
        forecast,
        x="forecast_month",
        y="forecast_npl_ratio_pct",
        color="scenario",
        markers=True,
        color_discrete_map=COLOR_MAP,
        title="Forward NPL trajectory versus risk appetite",
        labels={"forecast_npl_ratio_pct": "Forecast NPL ratio (%)", "forecast_month": "Forecast month"},
    )
    fig.add_hline(y=2.5, line_dash="dash", line_color="#e31b23", annotation_text="Risk appetite")
    return style_fig(fig, 420)


def plot_provision_forecast(forecast: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        forecast,
        x="forecast_month",
        y="forecast_provision_myr",
        color="scenario",
        barmode="group",
        color_discrete_map=COLOR_MAP,
        title="Provision outlook by scenario",
        labels={"forecast_provision_myr": "Forecast provision (MYR)", "forecast_month": "Forecast month"},
    )
    return style_fig(fig, 420)


def plot_waterfall(monthly: pd.DataFrame) -> go.Figure:
    last = monthly.tail(2)
    previous = float(last.iloc[0]["provision_myr"])
    current = float(last.iloc[1]["provision_myr"])
    change = current - previous
    fig = go.Figure(
        go.Waterfall(
            name="Provision movement",
            orientation="v",
            measure=["absolute", "relative", "total"],
            x=["Previous month", "Movement", "Current month"],
            text=[fmt_myr(previous), fmt_myr(change), fmt_myr(current)],
            y=[previous, change, current],
            connector={"line": {"color": "rgba(23,23,23,.25)"}},
            increasing={"marker": {"color": "#e31b23"}},
            decreasing={"marker": {"color": "#047857"}},
            totals={"marker": {"color": "#171717"}},
        )
    )
    fig.update_layout(title="Latest provision movement bridge", yaxis_title="Provision (MYR)")
    return style_fig(fig, 360)


def plot_top_deterioration(filtered: pd.DataFrame) -> go.Figure:
    monthly_product = filtered.groupby(["as_of_month", "product_type"]).agg(
        exposure=("ead_myr", "sum"),
        npl=("npl_amount_myr", "sum"),
        provision=("provision_myr", "sum"),
    ).reset_index()
    monthly_product["npl_ratio_pct"] = monthly_product["npl"] / monthly_product["exposure"] * 100
    last_month = monthly_product["as_of_month"].max()
    prev_month = monthly_product[monthly_product["as_of_month"] < last_month]["as_of_month"].max()
    latest = monthly_product[monthly_product["as_of_month"] == last_month]
    prev = monthly_product[monthly_product["as_of_month"] == prev_month][["product_type", "npl_ratio_pct"]].rename(columns={"npl_ratio_pct": "prev_npl_ratio_pct"})
    joined = latest.merge(prev, on="product_type", how="left")
    joined["npl_change_bps"] = (joined["npl_ratio_pct"] - joined["prev_npl_ratio_pct"]) * 100
    joined = joined.sort_values("npl_change_bps", ascending=True)
    fig = px.bar(
        joined,
        x="npl_change_bps",
        y="product_type",
        orientation="h",
        color="product_type",
        color_discrete_map=COLOR_MAP,
        title="Latest month deterioration: NPL ratio change by product",
        labels={"npl_change_bps": "MoM NPL ratio change (bps)", "product_type": "Product"},
    )
    fig.update_layout(showlegend=False)
    return style_fig(fig, 360)


def executive_sentence(latest: pd.Series, forecast: pd.DataFrame) -> str:
    base = forecast[forecast["scenario"] == "Base"].sort_values("forecast_month")
    breach = base[base["risk_appetite_breach_flag"] == 1]
    if breach.empty:
        breach_text = "base case remains within the 2.5% NPL appetite over the next six months"
    else:
        breach_month = breach.iloc[0]["forecast_month"].strftime("%b %Y")
        breach_text = f"base case breaches the 2.5% NPL appetite from {breach_month}"
    return (
        f"Latest portfolio NPL ratio is {latest['npl_ratio_pct']:.2f}% with provision coverage at "
        f"{latest['coverage_ratio_pct']:.1f}%; forecast indicates the {breach_text}."
    )


def main() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    monthly_raw, portfolio, alerts, forecast, macro, sources = load_data()

    products = sorted(portfolio["product_type"].unique())
    segments = sorted(portfolio["customer_segment"].unique())
    regions = sorted(portfolio["region"].unique())

    with st.sidebar:
        st.markdown("### Portfolio lens")
        selected_products = st.multiselect("Product", products, default=products)
        selected_segments = st.multiselect("Customer segment", segments, default=segments)
        selected_regions = st.multiselect("Region", regions, default=regions)
        month_options = sorted(portfolio["as_of_month"].dropna().unique())
        selected_month = st.selectbox(
            "Management reporting month",
            month_options,
            index=len(month_options) - 1,
            format_func=lambda x: pd.Timestamp(x).strftime("%b %Y"),
        )
        selected_month = pd.Timestamp(selected_month)
        st.markdown("---")
        st.markdown("### Data basis")
        st.caption("Public-source registry + proxy macro curve + synthetic calibrated loan-level expansion.")
        st.caption("No confidential OCBC or customer-level bank data is used.")

    filtered = make_filtered(portfolio, selected_products, selected_segments, selected_regions)
    if filtered.empty:
        st.warning("No records match the current filters.")
        st.stop()

    monthly = aggregate_filtered_monthly(filtered)
    latest = monthly[monthly["as_of_month"] == selected_month]
    if latest.empty:
        latest = monthly.sort_values("as_of_month").tail(1)
        selected_month = pd.Timestamp(latest.iloc[0]["as_of_month"])
    latest = latest.iloc[0]
    prev = monthly[monthly["as_of_month"] < selected_month].tail(1)
    prev_npl = float(prev.iloc[0]["npl_ratio_pct"]) if not prev.empty else np.nan
    npl_delta_bps = (float(latest["npl_ratio_pct"]) - prev_npl) * 100 if not np.isnan(prev_npl) else np.nan

    selected_alerts = alerts[
        (alerts["as_of_month"] == selected_month)
        & alerts["product_type"].isin(selected_products)
        & alerts["customer_segment"].isin(selected_segments)
        & alerts["region"].isin(selected_regions)
    ].copy()
    medium_alerts = int((selected_alerts["alert_severity"] == "Medium").sum()) if not selected_alerts.empty else 0
    high_alerts = int((selected_alerts["alert_severity"] == "High").sum()) if not selected_alerts.empty else 0
    breach_count = int(selected_alerts["npl_breach_flag"].sum()) if not selected_alerts.empty else 0

    st.markdown(
        """
        <div class="hero-panel">
            <div class="story-kicker">CRO Office Decision Support Prototype</div>
            <h1>Credit Risk Portfolio Command Center</h1>
            <p class="subtle">
            A story-led dashboard that turns public banking indicators and a calibrated synthetic loan book into a committee-ready view of asset quality, provisioning pressure, risk appetite breaches, and forward NPL scenarios.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("## 1. Executive read-out")
    st.markdown(
        f"<div class='section-note'>{executive_sentence(latest, forecast)}</div>",
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        card("Total exposure", fmt_myr(float(latest["total_exposure_myr"])), f"{int(latest['loan_count']):,} active loan records")
    with c2:
        delta_text = "No prior month" if np.isnan(npl_delta_bps) else f"{npl_delta_bps:+.1f} bps MoM"
        delta_class = "bad" if not np.isnan(npl_delta_bps) and npl_delta_bps > 0 else "good"
        card("NPL ratio", fmt_pct(float(latest["npl_ratio_pct"]), 2), delta_text, delta_class)
    with c3:
        card("Provision", fmt_myr(float(latest["provision_myr"])), f"Ratio {fmt_pct(float(latest['provision_ratio_pct']), 2)}", "watch")
    with c4:
        card("Risk alerts", f"{breach_count:,}", f"{high_alerts} high / {medium_alerts} medium severity", "bad" if breach_count else "good")

    st.markdown("## 2. What changed?")
    story_a, story_b, story_c = st.columns(3)
    with story_a:
        memo(
            "Asset quality",
            "NPL pressure is the primary management signal.",
            "The command center tracks whether problem loans are rising faster than total exposure and whether the current trajectory moves outside appetite.",
        )
    with story_b:
        memo(
            "Provisioning impact",
            "Risk movement is translated into allowance pressure.",
            "Provision ratio, provision movement, and coverage ratio connect credit deterioration to potential P&L impact.",
        )
    with story_c:
        memo(
            "Management action",
            "The dashboard narrows attention to segments that need escalation.",
            "Risk appetite flags identify which product, customer segment, and region combinations require review.",
        )

    chart_a, chart_b = st.columns([1.15, 0.85])
    with chart_a:
        st.plotly_chart(plot_npl_and_provision(monthly), use_container_width=True)
    with chart_b:
        st.plotly_chart(plot_waterfall(monthly), use_container_width=True)

    st.markdown("## 3. Where is the deterioration coming from?")
    st.markdown(
        "<div class='section-note'>This section turns portfolio averages into decision targets: product, segment, and region. The aim is not to admire a chart; it is to decide where CRO Office should focus next.</div>",
        unsafe_allow_html=True,
    )
    d1, d2 = st.columns([1, 1])
    with d1:
        st.plotly_chart(plot_product_risk(filtered, selected_month), use_container_width=True)
    with d2:
        st.plotly_chart(plot_stage_mix(filtered, selected_month), use_container_width=True)

    d3, d4 = st.columns([0.9, 1.1])
    with d3:
        st.plotly_chart(plot_top_deterioration(filtered), use_container_width=True)
    with d4:
        month_df = filtered[filtered["as_of_month"] == selected_month]
        segment_table = month_df.groupby(["product_type", "customer_segment", "region"]).agg(
            exposure_myr=("ead_myr", "sum"),
            npl_amount_myr=("npl_amount_myr", "sum"),
            provision_myr=("provision_myr", "sum"),
            avg_pd_12m=("pd_12m", "mean"),
            loans=("loan_id", "count"),
        ).reset_index()
        segment_table["npl_ratio_pct"] = segment_table["npl_amount_myr"] / segment_table["exposure_myr"] * 100
        segment_table["provision_ratio_pct"] = segment_table["provision_myr"] / segment_table["exposure_myr"] * 100
        segment_table = segment_table.sort_values(["npl_ratio_pct", "exposure_myr"], ascending=[False, False]).head(12)
        st.markdown("### Top deteriorating segment combinations")
        st.dataframe(
            segment_table[[
                "product_type",
                "customer_segment",
                "region",
                "exposure_myr",
                "npl_ratio_pct",
                "provision_ratio_pct",
                "avg_pd_12m",
                "loans",
            ]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "exposure_myr": st.column_config.NumberColumn("Exposure", format="RM %.0f"),
                "npl_ratio_pct": st.column_config.NumberColumn("NPL %", format="%.2f%%"),
                "provision_ratio_pct": st.column_config.NumberColumn("Provision %", format="%.2f%%"),
                "avg_pd_12m": st.column_config.NumberColumn("Avg PD", format="%.2f%%"),
            },
        )

    st.markdown("## 4. What could happen next?")
    f1, f2 = st.columns(2)
    with f1:
        st.plotly_chart(plot_forecast(forecast), use_container_width=True)
    with f2:
        st.plotly_chart(plot_provision_forecast(forecast), use_container_width=True)

    forecast_story = forecast.sort_values(["scenario", "forecast_month"]).groupby("scenario").tail(1)
    base_end = forecast_story[forecast_story["scenario"] == "Base"].iloc[0]
    stress_end = forecast_story[forecast_story["scenario"] == "Stress"].iloc[0]
    m1, m2, m3 = st.columns(3)
    with m1:
        memo(
            "Base case",
            f"NPL reaches {base_end['forecast_npl_ratio_pct']:.2f}% by {base_end['forecast_month'].strftime('%b %Y')}.",
            "If recent trend persists, management should monitor whether risk appetite breach becomes recurring rather than temporary.",
        )
    with m2:
        memo(
            "Stress case",
            f"NPL reaches {stress_end['forecast_npl_ratio_pct']:.2f}% by {stress_end['forecast_month'].strftime('%b %Y')}.",
            f"Provision could rise to {fmt_myr(float(stress_end['forecast_provision_myr']))}, creating a clear committee escalation point.",
        )
    with m3:
        memo(
            "Recommended action",
            "Move from passive reporting to targeted portfolio review.",
            "Prioritise unsecured retail and SME segments with high NPL ratio, rising PD, and material exposure concentration.",
        )

    st.markdown("## 5. Risk appetite watchlist")
    watchlist = selected_alerts.sort_values(
        ["alert_severity", "npl_breach_flag", "npl_ratio_pct", "exposure_myr"],
        ascending=[True, False, False, False],
    ).head(18)
    if watchlist.empty:
        st.info("No watchlist records for current filter selection.")
    else:
        st.dataframe(
            watchlist[[
                "product_type",
                "customer_segment",
                "region",
                "exposure_myr",
                "exposure_share_pct",
                "npl_ratio_pct",
                "npl_threshold_pct",
                "npl_breach_flag",
                "provision_ratio_pct",
                "alert_severity",
            ]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "exposure_myr": st.column_config.NumberColumn("Exposure", format="RM %.0f"),
                "exposure_share_pct": st.column_config.NumberColumn("Exposure share", format="%.2f%%"),
                "npl_ratio_pct": st.column_config.NumberColumn("NPL ratio", format="%.2f%%"),
                "npl_threshold_pct": st.column_config.NumberColumn("NPL appetite", format="%.2f%%"),
                "provision_ratio_pct": st.column_config.NumberColumn("Provision ratio", format="%.2f%%"),
            },
        )

    st.markdown("## 6. Data provenance and honesty")
    p1, p2 = st.columns([0.95, 1.05])
    with p1:
        st.markdown(
            """
            <div class="data-card" style="padding: 1.25rem 1.4rem;">
                <div class="label">Methodology</div>
                <div class="body">
                This prototype does not use confidential OCBC or customer-level banking data. Public sources define the real indicator context. The loan-level layer is synthetic and calibrated for dashboard demonstration, with each output table carrying a provenance label.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with p2:
        st.dataframe(
            sources[["source_id", "indicator_name", "country", "available_period_seen", "license_seen", "used_as"]],
            use_container_width=True,
            hide_index=True,
        )

    st.markdown(
        """
        <div class="footer-signature">
            Portfolio prototype prepared for OCBC CRO Office role positioning · design craft note by <a href="https://deerflow.tech" target="_blank">Deerflow</a>
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
