"""Streamlit presentation for hypothetical portfolio comparisons."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from fpi.dashboard_theme import INDIGO, TEAL, style_chart
from fpi.portfolio import (
    allocation, asset_correlations, concentration, drawdown_path, growth, performance, portfolio_returns,
    risk_shares, stress_result,
)
from fpi.portfolio_data import common_returns, demo_levels, read_levels

NAMES = ("Portfolio A", "Portfolio B")
COLORS = (TEAL, INDIGO)
LINE_STYLES = ("solid", "dash")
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


def brief_recovery(drawdown):
    if drawdown.trough is None:
        return "No drawdown"
    if drawdown.recovery is None:
        return "Unrecovered"
    months = drawdown.recovery_months
    return f"{months} month" if months == 1 else f"{months} months"


def performance_table(results):
    table = {
        name: [
            f"{result.annual_return:.2%}",
            f"{result.volatility:.2%}",
            f"{result.sharpe:.2f}" if result.sharpe is not None else "Unavailable",
            f"{result.drawdown.depth:.2%}",
            brief_recovery(result.drawdown),
        ]
        for name, result in zip(NAMES, results)
    }
    st.table(pd.DataFrame(table, index=[
        "Annualized return", "Annualized volatility", "Sharpe ratio",
        "Maximum drawdown", "Recovery from trough",
    ]), border="horizontal")


def finding_text(results):
    first, second = results
    first_depth, second_depth = [f"{result.drawdown.depth:.2%}" for result in results]
    if first_depth != second_depth:
        winner = 0 if first.drawdown.depth > second.drawdown.depth else 1
        name, other = NAMES[winner], NAMES[1 - winner]
        shallow, deep = results[winner].drawdown, results[1 - winner].drawdown
        lead = f"{name} had the shallower maximum drawdown."
        if shallow.recovery_months is not None and deep.recovery_months is not None:
            if shallow.recovery_months > deep.recovery_months:
                lead = f"{name}'s deepest drawdown was shallower, but recovery from its own trough took longer."
            elif shallow.recovery_months < deep.recovery_months:
                lead = f"{name}'s deepest drawdown was shallower, and recovery from its own trough was faster."
        recoveries = []
        for portfolio_name, drawdown in ((name, shallow), (other, deep)):
            if drawdown.trough is None:
                recoveries.append(f"{portfolio_name} had no drawdown.")
            elif drawdown.recovery is None:
                recoveries.append(f"{portfolio_name} had not recovered from its {drawdown.trough} trough by the end of the sample.")
            else:
                recoveries.append(
                    f"{portfolio_name} recovered from its {drawdown.trough} trough in {brief_recovery(drawdown)}."
                )
        return (
            lead,
            f"Maximum drawdown was {shallow.depth:.2%} for {name} and {deep.depth:.2%} for {other}. "
            + " ".join(recoveries),
        )

    first_vol, second_vol = [f"{result.volatility:.2%}" for result in results]
    if first_vol != second_vol:
        name = NAMES[0 if first.volatility < second.volatility else 1]
        return (
            f"{name} had lower annualized volatility.",
            f"Volatility was {first_vol} for Portfolio A and {second_vol} for Portfolio B. "
            f"Both had a maximum drawdown of {first_depth} at the displayed precision.",
        )
    return (
        "The portfolios had the same drawdown and volatility at the displayed precision.",
        f"Both showed a maximum drawdown of {first_depth} and annualized volatility of {first_vol}.",
    )


def render_paths(returns, results):
    for title, percent in (("Drawdown from prior peak", True), ("Cumulative growth", False)):
        st.subheader(title)
        st.caption("Percent below each portfolio’s prior peak." if percent else
                   "Growth index starts at 100 immediately before the first return month.")
        fig = go.Figure()
        for name, color, dash in zip(NAMES, COLORS, LINE_STYLES):
            wealth = growth(returns[name])
            values = drawdown_path(wealth) if percent else wealth * 100
            fig.add_scatter(
                x=values.index.to_timestamp("M"), y=values, name=name,
                mode="lines", line=dict(color=color, width=2.3, dash=dash),
                hovertemplate="%{y:.2%}" if percent else "%{y:,.2f}",
            )
        style_chart(fig, height=292, legend=True)
        fig.update_layout(hovermode="x unified")
        fig.update_yaxes(tickformat=".0%" if percent else ",.0f")
        st.plotly_chart(fig, width="stretch", theme=None)
        if percent:
            with st.expander("Drawdown and recovery dates"):
                for name, result in zip(NAMES, results):
                    dd = result.drawdown
                    if dd.peak is None:
                        st.write(f"{name} had no drawdown.")
                    else:
                        end = f"recovered {dd.recovery}" if dd.recovery else "unrecovered at sample end"
                        st.write(f"{name} · Peak {dd.peak} · Trough {dd.trough} · {end}")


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
        colorscale=[[0, INDIGO], [.5, "#F7F9FA"], [1, TEAL]],
        texttemplate="%{z:.2f}", hovertemplate="%{x} and %{y}<br>r = %{z:.2f}<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed")
    style_chart(fig, height=max(300, len(corr) * 32 + 125))
    st.plotly_chart(fig, width="stretch", theme=None)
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


def render(*, public_demo=False):
    st.title("Portfolio Risk Intelligence")
    results_area = st.container(key="portfolio_overview")
    research_finding = st.container(key="portfolio_finding")
    setup_label = "Portfolio setup · allocations, dates, and risk-free rate" if public_demo else (
        "Portfolio setup · data, allocations, dates, and risk-free rate"
    )
    with st.expander(setup_label):
        source = "Synthetic demo" if public_demo else st.radio(
            "Total-return data", ["Synthetic demo", "Import total-return CSV"], horizontal=True,
        )
        synthetic = source == "Synthetic demo"
        if synthetic:
            levels = demo_levels()
        else:
            st.write("Use licensed, completed month-end total-return levels with distributions reinvested and all assets in the same currency. Upload asset-level observations only.")
            upload = st.file_uploader("Monthly total-return levels", type=["csv"])
            provenance = st.text_input("Data provider and as-of date", placeholder="Provider name, YYYY-MM-DD")
            if upload is None or not provenance.strip():
                results_area.info("Add a total-return CSV and source in Portfolio setup to start the comparison.")
                return
            try:
                levels = read_levels(upload.getvalue())
            except ValueError as error:
                results_area.error(str(error))
                return

        assets = st.multiselect("Assets available to the portfolio builders", list(levels.columns), default=list(levels.columns[:3]))
        if not assets:
            results_area.info("Choose at least one asset in Portfolio setup.")
            return
        portfolios = build_weights(assets, source)
        if len(portfolios) != 2:
            results_area.warning("Both allocations must total 100%. Adjust the weights in Portfolio setup.")
            return
        holdings = list(dict.fromkeys(asset for weights in portfolios for asset in weights.index))
        try:
            coverage = common_returns(levels, holdings)
        except ValueError as error:
            results_area.warning(str(error))
            return

        available = coverage.returns
        month_col, rate_col = st.columns([2, 1])
        choices = list(available.index.astype(str))
        start, end = month_col.select_slider("Portfolio analysis period", options=choices, value=(choices[0], choices[-1]))
        risk_free = rate_col.number_input("Annual risk-free rate (%)", min_value=-99., max_value=100., value=0., step=.25)

    sample = available.loc[start:end]
    if len(sample) < 2:
        results_area.warning("In Portfolio setup, select at least two months for the risk calculations.")
        return

    comparison = pd.DataFrame({name: portfolio_returns(sample, weights) for name, weights in zip(NAMES, portfolios)})
    results = [performance(comparison[name], risk_free / 100) for name in NAMES]

    with results_area:
        label = "Synthetic demo" if synthetic else "Imported total-return data"
        st.html(f'<span class="fpi-source">{label}</span>')
        if not synthetic:
            st.caption(f"User-reported source and as-of date: {provenance.strip()}")
        st.caption(f"Shared analysis period {start} to {end} · {len(sample)} monthly returns")
        if (start, end) != (choices[0], choices[-1]):
            st.caption(f"Available shared coverage {choices[0]} to {choices[-1]}")
        st.caption(f"Monthly rebalancing · Annual risk-free rate {risk_free:.2f}%")
        if coverage.unavailable_months or coverage.complete_months_outside_run:
            st.warning(
                f"Coverage exclusions: {coverage.unavailable_months} months lacked a complete shared return. "
                f"{coverage.complete_months_outside_run} additional complete months were outside the longest contiguous run."
            )
        st.subheader("Executive overview")
        if len(sample) < 12:
            st.warning(
                "Short sample: With fewer than 12 monthly returns, annualized return and volatility "
                "can be unstable and should not be used as long-term expectations."
            )
        performance_table(results)

    with research_finding:
        st.subheader("Research Findings")
        headline, detail = finding_text(results)
        st.markdown(f"**{headline}** {detail}")
        st.caption(
            "These findings use invented observations. Returns are measured monthly." if synthetic else
            "These findings describe the imported sample. Monthly data can miss deeper losses within a month."
        )

    summary, risks, stress = st.tabs(["Comparison", "Diversification", "Stress testing"])
    with summary:
        render_paths(comparison, results)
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
