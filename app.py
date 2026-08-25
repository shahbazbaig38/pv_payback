"""
finpv – Streamlit Dashboard
============================
Interactive UI for configuring solar PV system parameters and visualising
energy-production & financial results for Finnish locations.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st
import plotly.graph_objects as go

# ---------------------------------------------------------------------------
# Make the *src* package importable when running from the repo root.
# ---------------------------------------------------------------------------
_SRC = Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from finpv import calculate_payback, list_cities  # noqa: E402
from finpv.locations import FINNISH_CITIES  # noqa: E402

# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="finpv – Solar PV Analysis for Finland",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Plotly dark-theme layout template (reusable)
# ---------------------------------------------------------------------------
_PLOTLY_LAYOUT = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#CBD5E1"),
    margin=dict(l=50, r=30, t=50, b=50),
    xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
    yaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
)

MONTH_NAMES = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]

st.title("☀️ finpv — Solar PV Analysis for Finland")
st.write(
    "Configure your system parameters in the sidebar, then press Calculate to "
    "explore production, savings, and payback results with interactive "
    "visualisations."
)

# ═══════════════════════════════════════════════════════════════════════════
# SIDEBAR — settings & parameters
# ═══════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## ⚙️ System Settings")

    # ── Location ──────────────────────────────────────────────
    st.markdown("### 📍 Location")
    location_mode = st.radio(
        "Choose location input",
        ["City name", "Custom coordinates"],
        horizontal=True,
        label_visibility="collapsed",
    )

    if location_mode == "City name":
        cities_sorted = sorted(
            FINNISH_CITIES.keys(), key=lambda c: c.capitalize()
        )
        city = st.selectbox(
            "City",
            cities_sorted,
            index=cities_sorted.index("kuopio"),
            format_func=lambda c: c.capitalize(),
        )
        location_value = city
    else:
        col_lat, col_lon = st.columns(2)
        with col_lat:
            lat = st.number_input("Latitude", 59.0, 70.5, 62.89, step=0.01, format="%.4f")
        with col_lon:
            lon = st.number_input("Longitude", 19.0, 32.0, 27.68, step=0.01, format="%.4f")
        location_value = (lat, lon)

    st.divider()

    # ── PV System ─────────────────────────────────────────────
    st.markdown("### 🔆 PV System")
    system_kwp = st.number_input(
        "System size (kWp)", min_value=0.5, max_value=500.0,
        value=8.0, step=0.5,
        help="Installed DC system size in kilowatt-peak.",
    )
    system_cost_eur = st.number_input(
        "Total cost (€)", min_value=100, max_value=500_000,
        value=9500, step=100,
        help="Total upfront installed cost in euros.",
    )
    tilt = st.slider(
        "Panel tilt (°)", 0, 90, 40,
        help="Tilt from horizontal. 40° is a good year-round compromise for Finland.",
    )
    azimuth = st.slider(
        "Panel azimuth (°)", 0, 360, 180,
        help="0 = North, 90 = East, 180 = South, 270 = West.",
    )
    system_losses = st.slider(
        "System losses (%)", 0, 50, 14,
        help="Inverter, wiring, soiling & snow losses.",
    ) / 100.0

    st.divider()

    # ── Electricity & Economics ────────────────────────────────
    st.markdown("### 💰 Economics")
    electricity_price = st.number_input(
        "Electricity price (€/kWh)", 0.01, 1.00, 0.15, step=0.01, format="%.2f",
        help="Retail price for self-consumed energy.",
    )
    self_consumption_ratio = st.slider(
        "Self-consumption (%)", 0, 100, 70,
        help="Fraction of production consumed on-site.",
    ) / 100.0
    export_price = st.number_input(
        "Export price (€/kWh)", 0.00, 1.00, 0.03, step=0.01, format="%.2f",
        help="Price for surplus energy sold to the grid.",
    )
    price_inflation = st.slider(
        "Price inflation (%/yr)", 0.0, 10.0, 2.0, step=0.1,
        help="Annual electricity price growth.",
    ) / 100.0
    discount_rate = st.slider(
        "Discount rate (%/yr)", 0.0, 15.0, 3.0, step=0.1,
        help="Used for NPV calculation.",
    ) / 100.0
    degradation_rate = st.slider(
        "Degradation rate (%/yr)", 0.0, 3.0, 0.5, step=0.1,
        help="Annual panel output loss.",
    ) / 100.0
    lifetime_years = st.slider(
        "System lifetime (years)", 5, 40, 25,
        help="Analysis horizon.",
    )

    st.divider()
    run_btn = st.button("🚀  Calculate", width='stretch', type="primary")

# ═══════════════════════════════════════════════════════════════════════════
# MAIN AREA — results
# ═══════════════════════════════════════════════════════════════════════════
if not run_btn and "result" not in st.session_state:
    st.info("👈 Configure your system in the sidebar and press **Calculate**.")
    st.stop()

if run_btn:
    with st.spinner("Fetching PVGIS irradiance data & running analysis …"):
        try:
            result = calculate_payback(
                location=location_value,
                system_kwp=system_kwp,
                system_cost_eur=system_cost_eur,
                electricity_price_eur_per_kwh=electricity_price,
                tilt=tilt,
                azimuth=azimuth,
                system_losses=system_losses,
                self_consumption_ratio=self_consumption_ratio,
                export_price_eur_per_kwh=export_price,
                price_inflation=price_inflation,
                discount_rate=discount_rate,
                degradation_rate=degradation_rate,
                lifetime_years=lifetime_years,
            )
            st.session_state["result"] = result
            st.session_state["params"] = {
                "location": location_value,
                "system_kwp": system_kwp,
                "system_cost_eur": system_cost_eur,
                "electricity_price": electricity_price,
                "self_consumption_ratio": self_consumption_ratio,
                "export_price": export_price,
                "lifetime_years": lifetime_years,
                "degradation_rate": degradation_rate,
                "discount_rate": discount_rate,
                "price_inflation": price_inflation,
            }
        except Exception as exc:
            st.error(f"❌  Analysis failed: {exc}")
            st.stop()

result = st.session_state["result"]
params = st.session_state["params"]

# ── KPI cards ─────────────────────────────────────────────────────────────
st.subheader("📊 Key Results")

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Annual Production", f"{result.annual_kwh:,.0f} kWh")
k2.metric("Specific Yield", f"{result.specific_yield_kwh_per_kwp:,.0f} kWh/kWp")
k3.metric("Year-1 Savings", f"€{result.annual_savings_eur:,.0f}")
k4.metric(
    "Payback Period",
    f"{result.simple_payback_years:.1f} yr" if result.simple_payback_years else "N/A",
)
k5.metric("25-yr NPV", f"€{result.npv_eur:,.0f}")

# ── Charts ────────────────────────────────────────────────────────────────
st.subheader("📈 Visualisations")

# Row 1 — Monthly production  +  Cumulative cashflow
col_a, col_b = st.columns(2)

with col_a:
    months = list(range(1, 13))
    kwh_vals = [result.monthly_kwh.get(m, 0) for m in months]

    fig_monthly = go.Figure()
    fig_monthly.add_trace(
        go.Bar(
            x=MONTH_NAMES,
            y=kwh_vals,
            marker=dict(
                color=kwh_vals,
                colorscale=[[0, "#1E3A5F"], [0.5, "#F59E0B"], [1, "#FBBF24"]],
                cornerradius=6,
                line=dict(width=0),
            ),
            hovertemplate="<b>%{x}</b><br>%{y:,.0f} kWh<extra></extra>",
        )
    )
    fig_monthly.update_layout(
        title="Monthly Energy Production (kWh)",
        xaxis_title="Month",
        yaxis_title="kWh",
        showlegend=False,
        **_PLOTLY_LAYOUT,
    )
    st.plotly_chart(fig_monthly, width='stretch')

with col_b:
    cashflow = result.yearly_cumulative_cashflow
    years = list(range(len(cashflow)))
    colors = ["#34D399" if v >= 0 else "#F87171" for v in cashflow]

    fig_cashflow = go.Figure()
    fig_cashflow.add_trace(
        go.Scatter(
            x=years,
            y=cashflow,
            mode="lines+markers",
            line=dict(width=3, color="#F59E0B"),
            marker=dict(size=6, color=colors, line=dict(width=1, color="#0F172A")),
            fill="tozeroy",
            fillcolor="rgba(245, 158, 11, 0.08)",
            hovertemplate="<b>Year %{x}</b><br>€%{y:,.0f}<extra></extra>",
        )
    )
    # Payback line
    if result.simple_payback_years:
        fig_cashflow.add_vline(
            x=result.simple_payback_years,
            line_dash="dash",
            line_color="#34D399",
            annotation_text=f"Payback: {result.simple_payback_years:.1f} yr",
            annotation_font_color="#34D399",
        )
    fig_cashflow.add_hline(y=0, line_dash="dot", line_color="rgba(255,255,255,0.15)")
    fig_cashflow.update_layout(
        title="Cumulative Cash Flow (€)",
        xaxis_title="Year",
        yaxis_title="€",
        showlegend=False,
        **_PLOTLY_LAYOUT,
    )
    st.plotly_chart(fig_cashflow, width='stretch')

# Row 2 — Yearly savings breakdown  +  Energy split donut
col_c, col_d = st.columns(2)

with col_c:
    # Build yearly savings series with degradation + inflation
    yr_savings_self = []
    yr_savings_export = []
    annual_kwh = result.annual_kwh
    sc = params["self_consumption_ratio"]
    ep = params["electricity_price"]
    xp = params["export_price"]
    pi = params["price_inflation"]
    dr = params["degradation_rate"]

    for y in range(1, params["lifetime_years"] + 1):
        prod_factor = (1 - dr) ** (y - 1)
        price_factor = (1 + pi) ** (y - 1)
        self_kwh = annual_kwh * sc * prod_factor
        exp_kwh = annual_kwh * (1 - sc) * prod_factor
        yr_savings_self.append(self_kwh * ep * price_factor)
        yr_savings_export.append(exp_kwh * xp * price_factor)

    fig_savings = go.Figure()
    fig_savings.add_trace(
        go.Bar(
            name="Self-consumption savings",
            x=list(range(1, params["lifetime_years"] + 1)),
            y=yr_savings_self,
            marker_color="#FBBF24",
            hovertemplate="Year %{x}<br>€%{y:,.0f}<extra></extra>",
        )
    )
    fig_savings.add_trace(
        go.Bar(
            name="Export revenue",
            x=list(range(1, params["lifetime_years"] + 1)),
            y=yr_savings_export,
            marker_color="#60A5FA",
            hovertemplate="Year %{x}<br>€%{y:,.0f}<extra></extra>",
        )
    )
    fig_savings.update_layout(
        title="Yearly Savings Breakdown (€)",
        xaxis_title="Year",
        yaxis_title="€",
        barmode="stack",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        **_PLOTLY_LAYOUT,
    )
    st.plotly_chart(fig_savings, width='stretch')

with col_d:
    self_kwh_total = result.annual_kwh * sc
    export_kwh_total = result.annual_kwh * (1 - sc)

    fig_donut = go.Figure()
    fig_donut.add_trace(
        go.Pie(
            labels=["Self-consumed", "Exported"],
            values=[self_kwh_total, export_kwh_total],
            hole=0.55,
            marker=dict(
                colors=["#FBBF24", "#60A5FA"],
                line=dict(color="#0F172A", width=2),
            ),
            textinfo="label+percent",
            textfont=dict(size=13),
            hovertemplate="<b>%{label}</b><br>%{value:,.0f} kWh (%{percent})<extra></extra>",
        )
    )
    fig_donut.update_layout(
        title="Energy Allocation (Year 1)",
        showlegend=False,
        annotations=[
            dict(
                text=f"<b>{result.annual_kwh:,.0f}</b><br>kWh",
                x=0.5, y=0.5,
                font_size=16, font_color="#FBBF24",
                showarrow=False,
            )
        ],
        **_PLOTLY_LAYOUT,
    )
    st.plotly_chart(fig_donut, width='stretch')

# Row 3 — Production degradation over lifetime
st.subheader("📉 Production Over Lifetime")

yearly_production = [
    result.annual_kwh * (1 - params["degradation_rate"]) ** (y - 1)
    for y in range(1, params["lifetime_years"] + 1)
]

fig_degrade = go.Figure()
fig_degrade.add_trace(
    go.Scatter(
        x=list(range(1, params["lifetime_years"] + 1)),
        y=yearly_production,
        mode="lines+markers",
        line=dict(width=3, color="#FBBF24", shape="spline"),
        marker=dict(size=5, color="#F59E0B"),
        fill="tozeroy",
        fillcolor="rgba(251, 191, 36, 0.06)",
        hovertemplate="<b>Year %{x}</b><br>%{y:,.0f} kWh<extra></extra>",
    )
)
fig_degrade.update_layout(
    title=f"Projected Annual Production (degradation: {params['degradation_rate']*100:.1f}%/yr)",
    xaxis_title="Year",
    yaxis_title="kWh",
    showlegend=False,
    **_PLOTLY_LAYOUT,
)
st.plotly_chart(fig_degrade, width='stretch')

# ── Detailed monthly table ────────────────────────────────────────────────
st.subheader("📋 Monthly Breakdown")

import pandas as pd  # noqa: E402

monthly_df = pd.DataFrame(
    {
        "Month": MONTH_NAMES,
        "Production (kWh)": [result.monthly_kwh.get(m, 0) for m in range(1, 13)],
        "Self-consumed (kWh)": [
            result.monthly_kwh.get(m, 0) * sc for m in range(1, 13)
        ],
        "Exported (kWh)": [
            result.monthly_kwh.get(m, 0) * (1 - sc) for m in range(1, 13)
        ],
        "Savings (€)": [
            result.monthly_kwh.get(m, 0) * sc * ep
            + result.monthly_kwh.get(m, 0) * (1 - sc) * xp
            for m in range(1, 13)
        ],
    }
)
monthly_df.loc[len(monthly_df)] = [
    "TOTAL",
    monthly_df["Production (kWh)"].sum(),
    monthly_df["Self-consumed (kWh)"].sum(),
    monthly_df["Exported (kWh)"].sum(),
    monthly_df["Savings (€)"].sum(),
]

st.dataframe(
    monthly_df.style.format(
        {
            "Production (kWh)": "{:,.0f}",
            "Self-consumed (kWh)": "{:,.0f}",
            "Exported (kWh)": "{:,.0f}",
            "Savings (€)": "{:,.2f}",
        },
        subset=pd.IndexSlice[:, monthly_df.columns[1:]],
    ),
    width='stretch',
    hide_index=True,
)

# ── Summary & assumptions ────────────────────────────────────────────────
with st.expander("🔍 Input Parameters Summary"):
    loc_display = (
        params["location"].capitalize()
        if isinstance(params["location"], str)
        else f"({params['location'][0]:.4f}, {params['location'][1]:.4f})"
    )
    st.markdown(
        f"""
| Parameter | Value |
|-----------|-------|
| **Location** | {loc_display} |
| **System size** | {params['system_kwp']} kWp |
| **System cost** | €{params['system_cost_eur']:,} |
| **Electricity price** | €{params['electricity_price']:.2f}/kWh |
| **Self-consumption** | {params['self_consumption_ratio']*100:.0f}% |
| **Export price** | €{params['export_price']:.2f}/kWh |
| **Price inflation** | {params['price_inflation']*100:.1f}%/yr |
| **Discount rate** | {params['discount_rate']*100:.1f}%/yr |
| **Degradation** | {params['degradation_rate']*100:.1f}%/yr |
| **Lifetime** | {params['lifetime_years']} years |
"""
    )

# ── Footer ────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption(
    "Built with **finpv** · Data from PVGIS (© European Commission) · "
    "Developed as part of the Turva-akku project at Savonia UAS, "
    "funded by Pohjois-Savo Liitto & co-funded by the EU."
)
