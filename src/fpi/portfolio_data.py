"""Monthly total-return levels and their common coverage."""

import csv
from dataclasses import dataclass
from datetime import date, datetime
from io import StringIO
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class ReturnCoverage:
    returns: pd.DataFrame
    unavailable_months: int
    complete_months_outside_run: int


def read_levels(payload: bytes, *, as_of: date | None = None) -> pd.DataFrame:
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
    current_month = pd.Period(as_of or datetime.now(ZoneInfo("America/New_York")).date(), freq="M")
    if (months >= current_month).any():
        raise ValueError("Remove the current and future months. The analysis uses completed calendar months only.")
    blank = frame.apply(lambda column: column.str.strip().eq(""))
    try:
        levels = frame.mask(blank).astype(float)
    except ValueError as error:
        raise ValueError("Asset levels must be numbers or blank.") from error
    invalid = (~np.isfinite(levels) | (levels <= 0)) & ~blank
    if invalid.any().any():
        raise ValueError("Asset levels must be positive and finite.")
    levels.index = months
    return levels.sort_index()


def common_returns(levels: pd.DataFrame, assets: list[str]) -> ReturnCoverage:
    """Use the longest contiguous block of complete returns, favoring recent ties."""
    selected = levels[assets]
    calendar = pd.period_range(selected.index.min(), selected.index.max(), freq="M")
    returns = selected.reindex(calendar).pct_change(fill_method=None).iloc[1:]
    invalid = (~np.isfinite(returns) | (returns <= -1)) & returns.notna()
    if invalid.any().any():
        raise ValueError("Some levels produce returns outside supported numeric precision. Check the input levels.")
    complete = returns.dropna()
    if complete.empty:
        raise ValueError("The holdings have no shared consecutive monthly levels.")
    blocks = list(complete.groupby(complete.index.asi8 - np.arange(len(complete))))
    _, longest = max(blocks, key=lambda item: (len(item[1]), item[1].index[-1]))
    if len(longest) < 2:
        raise ValueError("The holdings need at least two consecutive shared monthly returns.")
    return ReturnCoverage(longest, len(returns) - len(complete), len(complete) - len(longest))


DEMO_SHOCK_MONTHS = ("2008-09", "2008-10", "2020-03")
DEMO_EQUITY_SHOCK = -0.11
DEMO_BOND_SHOCK = -0.02


def demo_levels(shock_months: tuple[str, ...] = DEMO_SHOCK_MONTHS) -> pd.DataFrame:
    """Invent three assets and two shocks solely to demonstrate the workflow."""
    months = pd.period_range("2006-12", "2024-12", freq="M", name="month")
    rng = np.random.default_rng(217)
    stock = rng.normal(0.007, 0.038, len(months))
    bond = rng.normal(0.002, 0.014, len(months)) - 0.12 * (stock - 0.007)
    treasury = rng.normal(0.0014, 0.002, len(months))
    # Compare Periods with Periods: PeriodIndex.isin() silently matches no plain strings.
    shock = months.isin(pd.PeriodIndex(shock_months, freq="M"))
    if shock.sum() != len(set(shock_months)):
        raise ValueError("Every demo shock month must fall inside the demo period.")
    stock[shock] += DEMO_EQUITY_SHOCK
    bond[shock] += DEMO_BOND_SHOCK
    returns = pd.DataFrame({"Equity fund": stock, "Bond fund": bond, "Cash proxy": treasury}, index=months)
    return (1 + returns).cumprod() * 100
