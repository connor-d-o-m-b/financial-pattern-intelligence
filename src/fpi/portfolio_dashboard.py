"""Streamlit presentation for hypothetical portfolio comparisons."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from fpi.portfolio import (
    allocation, asset_correlations, concentration, drawdown_path, growth, performance, portfolio_returns,
    risk_shares, stress_result,
)
from fpi.portfolio_data import common_returns, demo_levels, read_levels

NAMES = ("Portfolio A", "Portfolio B")
COLORS = ("#17685F", "#4966AA")
HISTORICAL_WINDOWS = (
    ("Global financial crisis", "2007-10", "2009-03"),
    ("COVID-19 market selloff", "2020-02", "2020-03"),
    ("2022 stock and bond downturn", "2022-01", "2022-12"),
)


def build_weights(assets, source):
    columns = st.columns(2)
    portfolios = []
    for index, (name, column) in enumerate(zip(NAMES, columns)):
        with column, st.container(border=True):
            st.subheader(name)
            defaults = ([70., 25., 5.], [40., 50., 10.])[index] if source == "Synthetic demo" and len(assets) == 3 else [100.] + [0.] * (len(assets) - 1)
            weights = {
                asset: st.number_input(
                    f"{asset} (%)", min_value=0., max_value=100., value=default,
                    step=1., format="%.2f", key=f"portfolio-{source}-{index}-{asset}",
                )
                for asset, default in zip(assets, defaults)
            }
            st.caption(f"Total allocation {sum(weights.values()):.2f}%")
            try:
                portfolios.append(allocation(weights))
            except ValueError as error:
                st.warning(str(error))
    return portfolios


def recovery_label(dd):
    if dd.trough is None:
        return "No drawdown"
    if dd.recovery is None:
        return f"Unrecovered · trough {dd.trough}"
    return f"{dd.recovery_months} months · {dd.trough} to {dd.recovery}"


def performance_table(returns, risk_free):
    results = [performance(returns[name], risk_free) for name in NAMES]
    table = {
        name: [
            f"{result.annual_return:.2%}",
            f"{result.volatility:.2%}",
            f"{result.sharpe:.2f}" if result.sharpe is not None else "Unavailable",
            f"{result.drawdown.depth:.2%}",
            recovery_label(result.drawdown).split(" · ", 1)[0],
        ]
        for name, result in zip(NAMES, results)
    }
    frame = pd.DataFrame(table, index=[
        "Annualized return", "Annualized volatility", "Sharpe ratio",
        "Maximum drawdown", "Recovery from trough",
    ])
    st.dataframe(
        frame, width="stretch",
        column_config={name: st.column_config.TextColumn(width=100) for name in NAMES},
    )
    with st.expander("Drawdown and recovery dates"):
        for name, result in zip(NAMES, results):
            dd = result.drawdown
            if dd.peak is None:
                st.write(f"{name} had no drawdown.")
            else:
                end = f"recovered {dd.recovery}" if dd.recovery else "unrecovered at sample end"
                st.write(f"{name} · Peak {dd.peak} · Trough {dd.trough} · {end}")
    return results


def findings(results, weights, synthetic):
    st.subheader("Research Findings")
    for i, (name, result, allocation_weights) in enumerate(zip(NAMES, results, weights)):
        other = results[1 - i]
        largest = allocation_weights.idxmax()
        effective = concentration(allocation_weights)[1]
        st.write(
            f"{name} allocated {allocation_weights[largest]:.1%} to its largest position ({largest}). "
            f"Its weight-based effective holding count was {effective:.2f}."
        )
        if result.volatility < other.volatility and abs(result.volatility - other.volatility) >= .00005:
            st.write(
                f"{name} had lower annualized volatility, at {result.volatility:.2%} versus {other.volatility:.2%}. "
                "This measures the spread of monthly returns during the selected sample."
            )
        if result.drawdown.depth < other.drawdown.depth and abs(result.drawdown.depth - other.drawdown.depth) >= .00005:
            st.write(
                f"{name} had the deeper peak-to-trough decline ({result.drawdown.depth:.2%}). "
                f"Recovery from its trough: {recovery_label(result.drawdown).lower()}."
            )
    if results[0].volatility == results[1].volatility and results[0].drawdown.depth == results[1].drawdown.depth:
        st.write("The two portfolios had the same measured volatility and maximum drawdown.")
    st.caption(
        "These findings use invented observations." if synthetic else
        "These findings describe the imported observations. Historical results do not predict future performance."
    )


def render_paths(returns):
    for title, percent in (("Growth index (starts at 100)", False), ("Drawdown from prior peak", True)):
        st.subheader(title)
        fig = go.Figure()
        for name, color in zip(NAMES, COLORS):
            wealth = growth(returns[name])
            values = drawdown_path(wealth) if percent else wealth * 100
            fig.add_scatter(
                x=values.index.to_timestamp("M"), y=values, name=name,
                mode="lines", line=dict(color=color, width=2),
                hovertemplate="%{x|%b %Y}<br>%{y:.2%}<extra>%{fullData.name}</extra>" if percent else
                "%{x|%b %Y}<br>%{y:,.2f}<extra>%{fullData.name}</extra>",
            )
        fig.update_yaxes(tickformat=".0%" if percent else ",.0f")
        fig.update_layout(height=315, margin=dict(l=30, r=12, t=12, b=16), legend=dict(orientation="h"))
        st.plotly_chart(fig, width="stretch")


def render_diversification(assets, portfolios):
    st.subheader("Diversification")
    measures = {}
    contributions = {}
    for name, weights in zip(NAMES, portfolios):
        hhi, effective = concentration(weights)
        measures[name] = [f"{weights.max():.2%}", f"{hhi:.3f}", f"{effective:.2f}"]
        shares = risk_shares(assets, weights)
        contributions[name] = [
            "Not held" if asset not in weights else
            f"{shares.loc[asset]:.2%}" if pd.notna(shares.loc[asset]) else "Unavailable"
            for asset in assets.columns
        ]
    concentration_col, risk_col = st.columns(2)
    with concentration_col:
        st.markdown("**Allocation concentration**")
        st.dataframe(pd.DataFrame(measures, index=[
            "Largest weight", "Sum of squared weights", "Effective holdings",
        ]), width="stretch")
        st.caption("Effective holdings is the number of equally weighted positions with the same concentration.")
    with risk_col:
        st.markdown("**Share of portfolio variance**")
        st.dataframe(pd.DataFrame(contributions, index=assets.columns), width="stretch")
        st.caption("A negative share indicates the holding reduced variance in this sample. Portfolio variance near zero makes shares unavailable.")

    st.markdown("**Asset return correlations**")
    corr = asset_correlations(assets)
    fig = go.Figure(go.Heatmap(
        z=corr.to_numpy(), x=corr.columns, y=corr.index, zmin=-1, zmax=1, zmid=0,
        colorscale=[[0, "#4966AA"], [.5, "#F7F9FA"], [1, "#17685F"]],
        texttemplate="%{z:.2f}", hovertemplate="%{x} and %{y}<br>r = %{z:.2f}<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(height=max(300, len(corr) * 32 + 125), margin=dict(l=15, r=12, t=12, b=12))
    st.plotly_chart(fig, width="stretch")
    with st.expander("Correlation matrix as a table"):
        st.dataframe(corr.round(3), width="stretch")
        st.caption("Blank cells indicate that correlation was undefined, for example when an asset's return was constant.")


def render_stress(returns, synthetic):
    st.subheader("Stress testing")
    st.caption(
        "The demo windows contain invented observations." if synthetic else
        "Both portfolios are replayed over each complete event window with the same rebalancing rule."
    )
    windows = (
        (("Synthetic shock 1", "2008-09", "2009-03"), ("Synthetic shock 2", "2020-02", "2020-05"))
        if synthetic else HISTORICAL_WINDOWS
    )
    options = list(returns.index.astype(str))
    start, end = st.select_slider("Custom stress period", options=options, value=(options[0], options[min(5, len(options) - 1)]))
    for label, first, last in (*windows, ("Custom period", start, end)):
        st.markdown(f"**{label}** · {first} to {last}")
        comparison = {}
        start_month, end_month = pd.Period(first, "M"), pd.Period(last, "M")
        for name in NAMES:
            assessment = stress_result(returns[name], start_month, end_month)
            if assessment is not None:
                total, dd = assessment
                comparison[name] = [f"{total:.2%}", f"{dd.depth:.2%}"]
        if len(comparison) < len(NAMES):
            st.caption("Outside shared coverage.")
            continue
        st.dataframe(
            pd.DataFrame(comparison, index=["Cumulative return", "Maximum drawdown"]),
            width="stretch",
            column_config={name: st.column_config.TextColumn(width=100) for name in NAMES},
        )
    st.caption("Scenario drawdowns start from the value immediately before the first scenario month. Preset windows are measured only when fully covered by the selected analysis period.")


def render():
    st.title("Portfolio Risk Intelligence")
    st.caption("Compare two hypothetical allocations on the same monthly return history.")
    source = st.radio("Total-return data", ["Synthetic demo", "Import total-return CSV"], horizontal=True)
    synthetic = source == "Synthetic demo"
    if synthetic:
        levels = demo_levels()
        st.caption("Synthetic demo. The values and stress results are invented for illustration.")
    else:
        st.write("Use licensed, completed month-end total-return levels, with distributions reinvested and all assets in the same currency. Upload asset-level observations only.")
        upload = st.file_uploader("Monthly total-return levels", type=["csv"])
        provenance = st.text_input("Data provider and as-of date", placeholder="Provider name, YYYY-MM-DD")
        if upload is None or not provenance.strip():
            return
        try:
            levels = read_levels(upload.getvalue())
        except ValueError as error:
            st.error(str(error))
            return
        st.caption(f"Imported data · User-reported source and as-of date: {provenance.strip()}")

    with st.expander("Portfolio allocations", expanded=not synthetic):
        assets = st.multiselect("Assets available to the portfolio builders", list(levels.columns), default=list(levels.columns[:3]))
        if not assets:
            st.info("Choose at least one asset.")
            return
        portfolios = build_weights(assets, source)
        if len(portfolios) != 2:
            return
    allocation_summary = [
        name + " · " + ", ".join(f"{asset} {weight:.2%}" for asset, weight in weights.items())
        for name, weights in zip(NAMES, portfolios)
    ]
    st.caption("  |  ".join(allocation_summary))
    holdings = list(dict.fromkeys(asset for weights in portfolios for asset in weights.index))
    try:
        coverage = common_returns(levels, holdings)
    except ValueError as error:
        st.warning(str(error))
        return

    available = coverage.returns
    if coverage.unavailable_months or coverage.complete_months_outside_run:
        st.warning(
            f"Coverage exclusions: {coverage.unavailable_months} months lacked a complete shared return. "
            f"{coverage.complete_months_outside_run} additional complete months were outside the longest contiguous run. "
            "Both portfolios use only the same continuous sample."
        )

    month_col, rate_col = st.columns([2, 1])
    choices = list(available.index.astype(str))
    start, end = month_col.select_slider("Portfolio analysis period", options=choices, value=(choices[0], choices[-1]))
    risk_free = rate_col.number_input("Annual risk-free rate (%)", min_value=-99., max_value=100., value=0., step=.25)
    sample = available.loc[start:end]
    st.caption(
        f"Shared contiguous coverage {choices[0]} to {choices[-1]} · Selected {start} to {end} · "
        f"{len(sample)} monthly returns · Monthly rebalancing"
    )
    if len(sample) < 2:
        st.warning("Select at least two months for the risk calculations.")
        return

    comparison = pd.DataFrame({name: portfolio_returns(sample, weights) for name, weights in zip(NAMES, portfolios)})
    summary, risks, stress = st.tabs(["Comparison", "Diversification", "Stress testing"])
    with summary:
        results = performance_table(comparison, risk_free / 100)
        findings(results, portfolios, synthetic)
        render_paths(comparison)
    with risks:
        render_diversification(sample, portfolios)
    with stress:
        render_stress(comparison, synthetic)
    with st.expander("Data and calculation assumptions"):
        st.write(
            "Returns are changes in total-return levels. Target weights reset at the prior month-end, before the next month’s return. "
            "Trading costs, taxes, fees outside the source series, and cash flows are excluded. "
            "Volatility and Sharpe use sample monthly standard deviation and square-root-of-12 scaling. "
            "Sharpe uses a constant effective annual risk-free rate converted to a monthly rate. "
            "Monthly sampling can miss intramonth losses. Imported adjustments, data rights, and currency are the uploader's responsibility."
        )
