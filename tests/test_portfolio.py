from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from fpi.portfolio import (
    allocation, concentration, growth, max_drawdown, performance, portfolio_returns, risk_shares,
    stress_result,
)
from fpi.portfolio_data import common_returns, read_levels

FIXTURE = Path(__file__).parent / "fixtures" / "total_return_levels.csv"


def test_alignment_and_rebalancing_without_filling():
    levels = read_levels(FIXTURE.read_bytes())
    pair = common_returns(levels, ["Equity", "Bond"])
    assert list(pair.index.astype(str)) == ["2024-02", "2024-03", "2024-04"]
    returns = portfolio_returns(pair, allocation({"Equity": 60, "Bond": 40}))
    # The first return is 60% × 10% + 40% × 0%. The second uses the same target weights.
    assert returns.tolist() == pytest.approx([0.06, -0.04, 0.06])
    assert growth(returns).iloc[-1] == pytest.approx(1.06 * .96 * 1.06)
    assert len(common_returns(levels, ["Bond"])) > len(pair)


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
    "month,A\n2020-01,1\n2020-02,2\n2020-03,0",
    "month,A\n2020-01,1\n2020-02,2,3\n2020-03,0",
])
def test_invalid_total_return_csv(csv):
    with pytest.raises(ValueError):
        read_levels(csv.encode())
