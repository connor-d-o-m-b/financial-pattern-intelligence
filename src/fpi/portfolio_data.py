"""Monthly total-return levels and their common coverage."""

import csv
from io import StringIO

import numpy as np
import pandas as pd


def read_levels(payload: bytes) -> pd.DataFrame:
    """Read calendar month labels and provider-adjusted, positive index levels."""
    try:
        rows = csv.reader(StringIO(payload.decode("utf-8-sig")), strict=True)
        columns = [column.strip() for column in next(rows)]
        if len(columns) < 2 or columns[0] != "month" or "" in columns or len(set(columns)) != len(columns):
            raise ValueError("Use month as the first header and distinct asset labels for the remaining columns.")
        records = [row for row in rows if row]
        if any(len(row) != len(columns) for row in records):
            raise ValueError("Each CSV row must contain one field per header.")
    except (UnicodeError, StopIteration, csv.Error) as error:
        raise ValueError("Supply a readable UTF-8 CSV with a header and monthly rows.") from error
    frame = pd.DataFrame(records, columns=columns)
    if len(frame) < 3 or not frame.month.str.fullmatch(r"\d{4}-(0[1-9]|1[0-2])").all():
        raise ValueError("Supply at least three monthly rows, using YYYY-MM in the month column.")
    months = pd.PeriodIndex(frame.pop("month"), freq="M", name="month")
    if months.has_duplicates:
        raise ValueError("Use one row per calendar month.")
    try:
        levels = frame.replace(r"^\s*$", np.nan, regex=True).astype(float)
    except ValueError as error:
        raise ValueError("Asset levels must be numbers or blank.") from error
    invalid = (~np.isfinite(levels) | (levels <= 0)) & levels.notna()
    if invalid.any().any():
        raise ValueError("Asset levels must be positive and finite.")
    levels.index = months
    return levels.sort_index()


def common_returns(levels: pd.DataFrame, assets: list[str]) -> pd.DataFrame:
    """Use the longest contiguous block of complete returns, favoring recent ties."""
    selected = levels[assets]
    calendar = pd.period_range(selected.index.min(), selected.index.max(), freq="M")
    returns = selected.reindex(calendar).pct_change(fill_method=None)
    complete = returns.loc[np.isfinite(returns).all(axis=1)]
    if complete.empty:
        raise ValueError("The holdings have no shared consecutive monthly levels.")
    blocks = list(complete.groupby(complete.index.asi8 - np.arange(len(complete))))
    _, longest = max(blocks, key=lambda item: (len(item[1]), item[1].index[-1]))
    if len(longest) < 2:
        raise ValueError("The holdings need at least two consecutive shared monthly returns.")
    return longest


def demo_levels() -> pd.DataFrame:
    """Invent three assets and two shocks solely to demonstrate the workflow."""
    months = pd.period_range("2006-12", "2024-12", freq="M", name="month")
    rng = np.random.default_rng(217)
    stock = rng.normal(0.007, 0.038, len(months))
    bond = rng.normal(0.002, 0.014, len(months)) - 0.12 * (stock - 0.007)
    treasury = rng.normal(0.0014, 0.002, len(months))
    shock = months.isin(["2008-09", "2008-10", "2020-03"])
    stock[shock] -= 0.11
    bond[shock] -= 0.02
    returns = pd.DataFrame({"Equity fund": stock, "Bond fund": bond, "Cash proxy": treasury}, index=months)
    return (1 + returns).cumprod() * 100
