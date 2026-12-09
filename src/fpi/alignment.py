"""Construct monthly observations without filling missing values."""

from datetime import date

import pandas as pd


def month_end_levels(values: pd.Series, as_of: date) -> pd.Series:
    """Select the last valid observation in each completed calendar month."""
    first_day = pd.Timestamp(as_of).replace(day=1)
    eligible = values.loc[values.index < first_day].dropna().sort_index()
    months = eligible.index.to_period("M")
    # Allow normal weekends and holidays while excluding stale month-end levels.
    near_end = (months.to_timestamp("M") - eligible.index).days <= 7
    return eligible[near_end].groupby(months[near_end]).tail(1)


def align_monthly(prices: pd.Series, yields: pd.Series, as_of: date) -> pd.DataFrame:
    """Align levels by month, then calculate changes across consecutive months."""
    monthly_columns = []
    for column, values in (("price", prices), ("yield", yields)):
        observed = month_end_levels(values, as_of)
        monthly_columns.append(pd.DataFrame(
            {column: observed.to_numpy(), f"{column}_date": observed.index},
            index=observed.index.to_period("M"),
        ))
    monthly = pd.concat(monthly_columns, axis=1).sort_index()
    overlap = monthly.dropna(subset=["price", "yield"])
    if overlap.empty:
        return monthly.iloc[:0].assign(price_return=float("nan"), yield_change=float("nan"))
    months = pd.period_range(overlap.index.min(), overlap.index.max(), freq="M")
    monthly = monthly.reindex(months)
    # A change requires consecutive months. Rounding removes floating-point
    # noise well below the precision of published levels and yields.
    return monthly.assign(
        price_return=(monthly.price.pct_change(fill_method=None) * 100).round(10),
        yield_change=(monthly["yield"].diff() * 100).round(10),
    )
