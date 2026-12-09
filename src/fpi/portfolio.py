"""Portfolio calculations for long-only, monthly rebalanced allocations."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

VOLATILITY_TOLERANCE = 1e-14


@dataclass(frozen=True)
class Drawdown:
    depth: float
    peak: pd.Period | None
    trough: pd.Period | None
    recovery: pd.Period | None

    @property
    def recovery_months(self) -> int | None:
        if self.trough is None or self.recovery is None:
            return None
        return self.recovery.ordinal - self.trough.ordinal


@dataclass(frozen=True)
class Performance:
    annual_return: float
    volatility: float
    sharpe: float | None
    drawdown: Drawdown


def allocation(percent: dict[str, float]) -> pd.Series:
    weights = pd.Series(percent, dtype=float)
    if not np.isfinite(weights).all() or (weights < 0).any() or not np.isclose(weights.sum(), 100, rtol=0, atol=1e-8):
        raise ValueError("Enter nonnegative weights totaling 100%.")
    return weights.loc[weights > 0] / weights.sum()


def portfolio_returns(returns: pd.DataFrame, weights: pd.Series) -> pd.Series:
    return returns[weights.index] @ weights


def growth(returns: pd.Series) -> pd.Series:
    initial = pd.Series([1.0], index=pd.PeriodIndex([returns.index[0] - 1]))
    return pd.concat([initial, (1 + returns).cumprod()])


def drawdown_path(wealth: pd.Series) -> pd.Series:
    return wealth / wealth.cummax() - 1


def max_drawdown(wealth: pd.Series) -> Drawdown:
    underwater = drawdown_path(wealth)
    trough = underwater.idxmin()
    depth = float(underwater.loc[trough])
    if abs(depth) < 1e-12:
        return Drawdown(0.0, None, None, None)
    before = wealth.loc[:trough]
    peak_value = before.max()
    peak = before.index[np.isclose(before, peak_value, rtol=1e-12, atol=0)][-1]
    after = wealth.loc[trough + 1:]
    recoveries = after.index[(after >= peak_value) | np.isclose(after, peak_value, rtol=1e-12, atol=0)]
    return Drawdown(depth, peak, trough, recoveries[0] if len(recoveries) else None)


def performance(returns: pd.Series, risk_free_annual: float) -> Performance:
    monthly_rf = (1 + risk_free_annual) ** (1 / 12) - 1
    wealth = growth(returns)
    measured_vol = returns.std(ddof=1)
    monthly_vol = measured_vol if measured_vol > VOLATILITY_TOLERANCE else 0.0
    sharpe = (returns.mean() - monthly_rf) / monthly_vol * np.sqrt(12) if monthly_vol else None
    return Performance(
        float(wealth.iloc[-1] ** (12 / len(returns)) - 1),
        float(monthly_vol * np.sqrt(12)),
        None if sharpe is None else float(sharpe),
        max_drawdown(wealth),
    )


def risk_shares(returns: pd.DataFrame, weights: pd.Series) -> pd.Series:
    held = returns[weights.index]
    centered = held - held.mean()
    portfolio_deviation = centered @ weights
    # Compute the denominator from the portfolio directly. Summing signed asset
    # contributions can lose precision when holdings nearly offset each other.
    variance_sum = portfolio_deviation @ portfolio_deviation
    if variance_sum <= (len(held) - 1) * VOLATILITY_TOLERANCE ** 2:
        return pd.Series(float("nan"), index=weights.index)
    return weights * (centered.T @ portfolio_deviation) / variance_sum


def asset_correlations(returns: pd.DataFrame) -> pd.DataFrame:
    variable = returns.std(ddof=1) > VOLATILITY_TOLERANCE
    # Correlate the variable columns and restore the rows and columns for constants.
    return returns.loc[:, variable].corr().reindex(index=returns.columns, columns=returns.columns)


def concentration(weights: pd.Series) -> tuple[float, float]:
    hhi = float((weights ** 2).sum())
    return hhi, 1 / hhi


def stress_result(returns: pd.Series, start: pd.Period, end: pd.Period) -> tuple[float, Drawdown] | None:
    period = returns.loc[start:end]
    if start > end or not period.index.equals(pd.period_range(start, end, freq="M")) or not np.isfinite(period).all():
        return None
    wealth = growth(period)
    return float(wealth.iloc[-1] - 1), max_drawdown(wealth)
