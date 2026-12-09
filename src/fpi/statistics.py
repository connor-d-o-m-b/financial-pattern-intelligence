"""Descriptive Pearson statistics and result-based interpretations."""

from dataclasses import dataclass

import pandas as pd

VARIABLES = ["price_return", "yield_change"]


@dataclass(frozen=True)
class Correlation:
    coefficient: float | None
    count: int
    start: pd.Period | None
    end: pd.Period | None


def summarize(data: pd.DataFrame) -> Correlation:
    pairs = data[VARIABLES].dropna()
    count = len(pairs)
    if count == 0:
        return Correlation(None, 0, None, None)
    coefficient = None
    if count >= 3 and pairs.nunique().min() > 1:
        value = pairs.price_return.corr(pairs.yield_change)
        if pd.notna(value):
            coefficient = float(value)
    return Correlation(coefficient, count, pairs.index[0], pairs.index[-1])


def rolling_correlation(data: pd.DataFrame, window: int) -> pd.Series:
    if window < 3:
        raise ValueError("Use at least three months for a rolling window.")
    result = pd.Series(float("nan"), index=data.index, name="pearson_r")
    for stop in range(window, len(data) + 1):
        stats = summarize(data.iloc[stop - window:stop])
        if stats.count == window and stats.coefficient is not None:
            result.iloc[stop - 1] = stats.coefficient
    return result


def format_coefficient(coefficient: float | None) -> str:
    if coefficient is None:
        return "Unavailable"
    rounded = round(coefficient, 2)
    return f"{rounded:+.2f}" if rounded else "0.00"


def interpret(
    result: Correlation, scope: str, variables: str = "S&P 500 price returns and Treasury yield changes",
) -> str:
    if result.coefficient is None:
        return f"{scope}: Pearson correlation is unavailable. It requires at least three paired months and variation in both series."
    coefficient = format_coefficient(result.coefficient)
    displayed = float(coefficient)
    if abs(displayed) < 0.10:
        description = "showed little linear association"
    elif displayed > 0:
        description = "tended to move in the same direction relative to their sample averages"
    else:
        description = "tended to move in opposite directions relative to their sample averages"
    return (
        f"{scope}: {variables} {description} "
        f"(r = {coefficient}, {result.count} paired months, "
        f"{result.start} through {result.end})."
    )
