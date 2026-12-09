from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from fpi.portfolio import (
    allocation, asset_correlations, concentration, growth, max_drawdown, performance, portfolio_returns, risk_shares,
    stress_result,
)
from fpi.portfolio_data import common_returns, read_levels

FIXTURE = Path(__file__).parent / "fixtures" / "total_return_levels.csv"


def test_alignment_and_rebalancing_without_filling():
    levels = read_levels(FIXTURE.read_bytes())
    coverage = common_returns(levels, ["Equity", "Bond"])
    assert coverage.unavailable_months == 2
    assert coverage.complete_months_outside_run == 2
    pair = coverage.returns
    assert list(pair.index.astype(str)) == ["2024-02", "2024-03", "2024-04"]
    returns = portfolio_returns(pair, allocation({"Equity": 60, "Bond": 40}))
    # The first return is 60% × 10% + 40% × 0%. The second uses the same target weights.
    assert returns.tolist() == pytest.approx([0.06, -0.04, 0.06])
    assert growth(returns).iloc[-1] == pytest.approx(1.06 * .96 * 1.06)
    assert len(common_returns(levels, ["Bond"]).returns) > len(pair)


def test_metrics_and_recovery_against_hand_calculation():
    returns = pd.Series([-.2, .25, .1], index=pd.period_range("2024-01", periods=3, freq="M"))
    result = performance(returns, 1.01 ** 12 - 1)
    assert result.annual_return == pytest.approx(1.1 ** 4 - 1)
    # Mean 5%, squared deviations sum to 0.105 over two degrees of freedom.
    assert result.volatility == pytest.approx(np.sqrt(.0525 * 12))
    assert result.sharpe == pytest.approx(.04 / np.sqrt(.0525) * np.sqrt(12))
    assert result.drawdown.depth == pytest.approx(-.2)
    assert str(result.drawdown.peak) == "2023-12"
    assert str(result.drawdown.recovery) == "2024-02"
    assert result.drawdown.recovery_months == 1
    assert max_drawdown(growth(returns.iloc[:1])).recovery is None
    assert performance(returns * 0, 0).sharpe is None


def test_variance_shares_and_concentration():
    # Var(B) is four times Var(A), and Cov(A,B)=0.
    returns = pd.DataFrame({"A": [-.1, -.1, .1, .1], "B": [-.2, .2, -.2, .2]})
    weights = allocation({"A": 50, "B": 50})
    assert risk_shares(returns, weights).tolist() == pytest.approx([.2, .8])
    assert concentration(weights) == pytest.approx((.5, 2))
    hedged = returns.assign(B=-returns.A)
    assert risk_shares(hedged, weights).isna().all()
    assert risk_shares(hedged, allocation({"A": 75, "B": 25})).tolist() == pytest.approx([1.5, -.5])


def test_stress_uses_full_window_and_resets_peak():
    dates = pd.period_range("2024-01", periods=4, freq="M")
    returns = pd.Series([.5, -.1, -.1, .1], index=dates)
    total, drawdown = stress_result(returns, dates[1], dates[2])
    assert total == pytest.approx(-.19)
    assert drawdown.depth == pytest.approx(-.19)
    assert drawdown.peak == dates[0]
    assert stress_result(returns, dates[0] - 1, dates[1]) is None


@pytest.mark.parametrize("weights", [{"A": 99}, {"A": -1, "B": 101}, {"A": float("nan")}])
def test_invalid_allocations(weights):
    with pytest.raises(ValueError, match="100%"):
        allocation(weights)


@pytest.mark.parametrize("csv", [
    "month,A,A\n2020-02,100,101",
    "month,A\n2020-01,1\n2020-01,2\n2020-02,3",
    "month,A\n2020-01,1\n2020-02,2\n2020-03,inf",
    "month,A\n2020-01,1\n2020-02,2\n2020-03,nan",
    "month,A\n2020-01,1\n2020-02,2\n2020-03,0",
    "month,A\n2020-01,1\n2020-02,2,3\n2020-03,0",
])
def test_invalid_total_return_csv(csv):
    with pytest.raises(ValueError):
        read_levels(csv.encode())


def test_concentrated_constant_negative_returns():
    dates = pd.period_range("2022-01", periods=12, freq="M")
    assets = pd.DataFrame({"Declining": [-.02] * 12, "Variable": np.linspace(-.1, .1, 12)}, index=dates)
    weights = allocation({"Declining": 100, "Variable": 0})
    result = performance(portfolio_returns(assets, weights), 0)
    assert result.annual_return == pytest.approx(.98 ** 12 - 1)
    assert result.volatility == 0
    assert result.sharpe is None
    assert result.drawdown.depth == pytest.approx(.98 ** 12 - 1)
    assert result.drawdown.peak == dates[0] - 1
    assert result.drawdown.trough == dates[-1]
    assert result.drawdown.recovery_months is None
    assert risk_shares(assets, weights).isna().all()
    assert concentration(weights) == (1, 1)


def test_effectively_constant_asset_has_no_correlations():
    returns = pd.DataFrame({"Constant": [.01, .01 + 1e-16, .01 - 1e-16], "Other": [.1, -.1, .3]})
    correlations = asset_correlations(returns)
    assert correlations.loc["Constant"].isna().all()
    assert correlations.loc["Other", "Other"] == pytest.approx(1)


def test_nearly_offsetting_positions_keep_signed_risk_shares():
    assets = pd.DataFrame({"A": [-.1, .1, -.1, .1], "B": [.1, -.1, .1, -.1]})
    weights = allocation({"A": 50.0001, "B": 49.9999})
    result = risk_shares(assets, weights)
    assert result.loc["A"] == pytest.approx(.500001 / .000002)
    assert result.loc["B"] == pytest.approx(-.499999 / .000002)
    assert result.sum() == pytest.approx(1, abs=1e-8)


def test_entirely_missing_month_and_latest_tied_complete_run():
    csv = b"month,A\n2024-01,100\n2024-02,102\n2024-03,104\n2024-05,106\n2024-06,108\n2024-07,110"
    coverage = common_returns(read_levels(csv), ["A"])
    assert coverage.returns.index.astype(str).tolist() == ["2024-06", "2024-07"]
    assert coverage.unavailable_months == 2
    assert coverage.complete_months_outside_run == 2


def test_stress_rejects_missing_or_nonfinite_returns():
    dates = pd.period_range("2024-01", periods=3, freq="M")
    values = pd.Series([.1, np.nan, -.1], index=dates)
    assert stress_result(values, dates[0], dates[-1]) is None
    assert stress_result(values.dropna(), dates[0], dates[-1]) is None


def test_rejects_incomplete_calendar_month():
    from datetime import date

    data = b"month,A\n2024-01,1\n2024-02,2\n2024-03,3"
    with pytest.raises(ValueError, match="completed calendar months"):
        read_levels(data, as_of=date(2024, 3, 31))
