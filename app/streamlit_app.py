from base64 import b64encode
from datetime import datetime
from os import environ
from zoneinfo import ZoneInfo

import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from fpi.alignment import align_monthly
from fpi.dashboard_theme import (
    BRAND, FAINT, INK, NAVY, PLOTLY_CONFIG, SLATE, STYLES, page_header, rail_title, section, strength_scale, style_chart,
)
from fpi.data import SERIES, DataError, fetch_fred, synthetic_market_levels
from fpi.portfolio_dashboard import render as render_portfolio
from fpi.statistics import format_coefficient, interpret, rolling_correlation, summarize

st.set_page_config(page_title="Financial Pattern Intelligence", layout="wide")
st.html(STYLES)

public_demo = environ.get("FPI_PUBLIC_DEMO") == "1"

METHOD = (
    "Monthly price return is the percentage change in the closing index level. "
    "It excludes dividends. Yield change is the difference in Treasury yields, in basis points. "
    "Each month uses the last available observation within seven calendar days of month-end for each series. "
    "Changes require consecutive calendar months. Rolling Pearson correlation requires a complete window."
)
LIMITS = (
    "Correlation does not establish causation. These are descriptive historical results. "
    "Adjacent rolling windows overlap. FRED's CSV contains the latest available history, "
    "with observation dates rather than point-in-time release timestamps. "
    "Use these results for retrospective research."
)


@st.cache_data(ttl=3600, show_spinner=False)
def load_series(series_id):
    return fetch_fred(series_id)


def render_market_chart(data, prior_dates, price_label, yield_label):
    months = data.index.to_timestamp("M")
    chart = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.16,
                          subplot_titles=(f"{price_label} (%)", f"{yield_label} (bp)"))
    for row, (column, title, unit, dates) in enumerate([
        ("price_return", price_label, "%", "price_date"),
        ("yield_change", yield_label, "bp", "yield_date"),
    ], start=1):
        previous = prior_dates[dates].reindex(data.index)
        chart.add_trace(go.Bar(
            x=months, y=data[column], name=title, marker_color=NAVY,
            customdata=list(zip(data[dates].dt.strftime("%Y-%m-%d").fillna(""),
                                previous.dt.strftime("%Y-%m-%d").fillna(""))),
            hovertemplate="%{x|%b %Y}<br>%{y:.2f} " + unit
            + "<br>Observations %{customdata[1]} to %{customdata[0]}<extra>%{fullData.name}</extra>",
        ), row=row, col=1)
        chart.update_yaxes(zeroline=True, row=row, col=1)
    style_chart(chart, height=380)
    chart.update_annotations(font=dict(size=13, color=INK), x=0, xanchor="left")
    chart.update_layout(hovermode="x", margin=dict(t=36))
    st.plotly_chart(chart, width="stretch", theme=None, config=PLOTLY_CONFIG)


def render_correlation_chart(rolling, window):
    ends = rolling.index
    starts = (ends - window + 1).astype(str)
    chart = go.Figure(go.Scatter(
        x=ends.to_timestamp("M"), y=rolling, customdata=starts, connectgaps=False,
        mode="lines", line=dict(color=NAVY, width=2), name=f"{window}-month r",
        hovertemplate="%{customdata} through %{x|%Y-%m}<br>r = %{y:+.2f}<extra></extra>",
    ))
    # Reference lines at the descriptive "strong" cutoff and at zero.
    for level in (-0.5, 0.5):
        chart.add_hline(
            y=level, line_dash="dot", line_width=1, line_color=FAINT,
            annotation_text=f"Strong {level:+.1f}", annotation_font=dict(size=11, color=SLATE),
            annotation_position="top left" if level > 0 else "bottom left",
        )
    chart.add_hline(y=0, line_width=1, line_color=FAINT)
    chart.update_yaxes(title_text="Pearson r", range=[-1.05, 1.05], dtick=0.5, tickformat="+.1f")
    style_chart(chart, height=320)
    chart.update_layout(hovermode="x")
    st.plotly_chart(chart, width="stretch", theme=None, config=PLOTLY_CONFIG)


def displayed(result):
    """The two-decimal coefficient the findings describe (display only)."""
    return float(format_coefficient(result.coefficient)) if result and result.coefficient is not None else None


with st.container(key="topbar"):
    st.html(BRAND)
    page = st.radio(
        "Workspace", ["Market Research", "Portfolio Risk Intelligence"],
        horizontal=True, label_visibility="collapsed",
    )
    st.html('<p class="fpi-notice">Descriptive research on past or synthetic data. Not a forecast or investment advice.</p>')
if page == "Portfolio Risk Intelligence":
    render_portfolio(public_demo=public_demo)
    st.stop()


st.html(page_header(
    "Market Research",
    "How monthly stock price returns and Treasury yield changes have moved together, measured with Pearson correlation.",
))
rail_col, main = st.container(key="layout").columns([1, 3], gap="large")
overview = main.container(key="market_overview")
with rail_col, st.container(key="rail"):
    st.html(rail_title("Analysis settings", "Results update as soon as a setting changes."))
    synthetic = public_demo or st.radio(
        "Market data", ["Synthetic demo", "FRED historical data"], horizontal=True,
    ) == "Synthetic demo"
    price_label = "Synthetic equity price return" if synthetic else "S&P 500 price return"
    yield_labels = {"DGS10": "Synthetic 10-year yield", "DGS2": "Synthetic 2-year yield"} if synthetic else SERIES
    picker = st.radio if public_demo else st.selectbox
    series_id = picker("Yield series", ["DGS10", "DGS2"], format_func=yield_labels.get)
    window_options = dict(index=2, format_func=lambda n: f"{n} months")
    window = (st.radio("Trailing window", [6, 12, 24, 36, 60], horizontal=True, **window_options) if public_demo
              else st.selectbox("Trailing window", [6, 12, 24, 36, 60], **window_options))

    if synthetic:
        price_levels, yield_levels = synthetic_market_levels(series_id)
        source_lines = ["Source: locally generated synthetic observations"]
        limitations = "These calculations use invented observations for illustration. Correlation does not establish causation."
    else:
        try:
            with overview, st.spinner("Loading FRED observations…"):
                prices, yields = load_series("SP500"), load_series(series_id)
        except DataError as error:
            overview.error(str(error))
            overview.button("Retry", on_click=load_series.clear)
            st.stop()
        price_levels, yield_levels = prices.values, yields.values
        source_lines = [
            f"{item.series_id} | {item.source_url} | retrieved {item.retrieved_at:%Y-%m-%d %H:%M UTC}"
            for item in (prices, yields)
        ]
        limitations = LIMITS

    as_of = datetime.now(ZoneInfo("America/New_York")).date()
    monthly = align_monthly(price_levels, yield_levels, as_of)
    available = monthly.dropna(subset=["price_return", "yield_change"])
    if len(available) < 3:
        overview.warning("The selected source supplied fewer than three paired months of changes. Choose another source or series.")
        st.stop()

    choices = list(monthly.loc[available.index[0]:available.index[-1]].index.astype(str))
    start, end = st.select_slider("Analysis period", options=choices, value=(choices[0], choices[-1]))
    st.caption(f"Available paired changes: {available.index[0]} to {available.index[-1]} ({len(available)} months).")

selected = monthly.loc[start:end].copy()
prior_dates = monthly[["price_date", "yield_date"]].shift()
summary = summarize(selected)
rolling = rolling_correlation(selected, window)
latest_end = rolling.last_valid_index()
latest = None
if latest_end is not None:
    latest = summarize(selected.loc[latest_end - window + 1:latest_end])

yield_label = yield_labels[series_id]
variables = f"{price_label}s and {yield_label[0].lower()}{yield_label[1:]} changes"
selected_text = interpret(summary, "Selected period", variables)
SIGN = (
    "Treasury prices fall when yields rise, so a positive r here means stock and Treasury prices tended "
    "to move in opposite directions. A negative r means they tended to move together."
)
rolling_text = interpret(latest, "Latest eligible window", variables) if latest else f"No eligible {window}-month correlation."
report = "\n\n".join([
    "Financial Pattern Intelligence",
    variables,
    f"Selected calendar period {start} through {end} | {window}-month trailing window",
    f"Available paired changes {available.index[0]} through {available.index[-1]} | {len(available)} months",
    selected_text, rolling_text, SIGN, METHOD, limitations, *source_lines,
])

with overview:
    with st.container(key="context"):
        st.caption(f"**Data** {'Synthetic demo' if synthetic else 'FRED historical data'}")
        st.caption(f"**Period** {start} to {end}")
        st.caption(f"**Yield** {yield_labels[series_id]}")
        st.caption(f"**Window** {window}-month Pearson")
    with st.container(key="figures"):
        metrics = st.columns(3)
        metrics[0].metric("Paired months", summary.count)
        metrics[1].metric(
            "Selected-period r", format_coefficient(summary.coefficient) if summary.coefficient is not None else "—",
            help="Pearson correlation of all paired months in the analysis period.",
        )
        metrics[2].metric(
            f"Latest {window}-month r", format_coefficient(latest.coefficient) if latest else "—",
            help=f"Pearson correlation of the most recent complete {window}-month window.",
        )

with main:
    with st.container(key="findings"):
        text_col, scale_col = st.columns([3, 2], gap="large")
        with text_col:
            st.subheader("Research Findings", anchor=False)
            st.write(selected_text)
            st.write(rolling_text)
            if latest and latest.end < selected.index[-1]:
                st.caption(f"The latest eligible window ends in {latest.end}. Later windows lacked complete pairs or variation in both series.")
            st.caption(SIGN)
            st.caption(limitations)
        with scale_col:
            markers = [(label, value, style) for label, value, style in (
                ("Selected period", displayed(summary), "filled"),
                ("Latest window", displayed(latest), "open"),
            ) if value is not None]
            if markers:
                st.html(strength_scale(markers))
            if public_demo:
                payload = b64encode(report.encode("utf-8")).decode("ascii")
                st.html(
                    f'<button type="button" class="fpi-download" data-fpi-report="{payload}">'
                    "Download research summary (.txt)</button>"
                )
            else:
                st.download_button(
                    "Download research summary (.txt)", report, "fpi-research-summary.txt",
                    mime="text/plain", on_click="ignore",
                )

    st.html(section("Rolling correlation", f"Each point is the Pearson r of the {window} months ending that month."))
    with st.container(key="panel_rolling"):
        if latest is None:
            st.info(
                f"No eligible {window}-month window in the selected period. Choose a longer period or a shorter window. "
                "A window needs consecutive paired months and variation in both series."
            )
        else:
            render_correlation_chart(rolling, window)

    with st.expander("Monthly market changes"):
        render_market_chart(selected, prior_dates, price_label, f"{yield_labels[series_id]} change")

    st.html(section("Data and methodology"))
    if synthetic:
        st.caption(source_lines[0])
    else:
        for item in (prices, yields):
            st.markdown(f"[FRED {item.series_id}]({item.source_url}), retrieved {item.retrieved_at:%Y-%m-%d %H:%M UTC}")
    st.write(METHOD)
    with st.expander("How to read Pearson correlation"):
        st.write(
            "Pearson r measures how closely two series vary together along a straight line. "
            "It divides their covariance by the product of their standard deviations, so percent returns "
            "and basis-point changes can be compared on the same −1 to +1 scale. "
            "A value near zero can still be consistent with a nonlinear relationship.\n\n"
            "Findings describe the displayed value: below 0.10 in absolute value is little linear association, "
            "0.10 to 0.29 is weak, 0.30 to 0.49 is moderate, and 0.50 or above is strong. "
            "These are descriptive conventions, not tests of statistical significance. "
            "Short windows can produce large coefficients by chance.\n\n"
            "Squaring r gives r². In a simple linear regression with an intercept, r² is the share of the sample's "
            "variation explained by the fitted straight line. For example, r = 0.17 gives r² ≈ 0.03, and r = 0.84 "
            "gives r² ≈ 0.71. r² describes fit within this sample only. It does not establish causation, "
            "predict future results, or show that a position would be an effective hedge. Correlation is one input "
            "to diversification analysis alongside volatility, allocations, drawdowns, and changing market conditions."
        )
