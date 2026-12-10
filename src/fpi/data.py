"""FRED CSV ingestion and source metadata."""

from dataclasses import dataclass
from datetime import datetime, timezone
from io import StringIO

import numpy as np
import pandas as pd

SERIES = {
    "SP500": "S&P 500 closing index",
    "DGS10": "10-year Treasury yield",
    "DGS2": "2-year Treasury yield",
}
FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv"


class DataError(RuntimeError):
    """Source data could not be retrieved or validated."""


@dataclass(frozen=True)
class Observations:
    series_id: str
    values: pd.Series
    retrieved_at: datetime

    @property
    def source_url(self) -> str:
        return f"https://fred.stlouisfed.org/series/{self.series_id}"


def parse_fred_csv(content: str, series_id: str) -> pd.Series:
    """Validate the response and retain dated missing observations."""
    try:
        frame = pd.read_csv(StringIO(content), dtype=str, keep_default_na=False)
        dates = pd.to_datetime(frame["observation_date"], format="%Y-%m-%d")
        values = pd.to_numeric(frame[series_id].replace({"": np.nan, ".": np.nan}))
        if dates.isna().any() or dates.duplicated().any():
            raise ValueError("Missing or duplicate observation dates")
        if not np.isfinite(values.dropna()).all() or values.notna().sum() == 0:
            raise ValueError("No usable observations or non-finite values")
        if series_id == "SP500" and (values.dropna() <= 0).any():
            raise ValueError("Index levels must be positive")
    except (KeyError, ValueError, pd.errors.ParserError) as error:
        raise DataError(f"Invalid FRED data for {series_id}: {error}") from error
    return pd.Series(values.to_numpy(dtype=float), index=pd.DatetimeIndex(dates), name=series_id).sort_index()


def fetch_fred(series_id: str) -> Observations:
    if series_id not in SERIES:
        raise ValueError(f"Unsupported FRED series: {series_id}")
    import requests  # imported here so the synthetic-only public demo need not install it

    try:
        response = requests.get(FRED_CSV, params={"id": series_id}, timeout=(5, 20))
        response.raise_for_status()
    except requests.RequestException as error:
        raise DataError(f"FRED could not supply {series_id}. Try again shortly.") from error
    return Observations(series_id, parse_fred_csv(response.text, series_id), datetime.now(timezone.utc))


def synthetic_market_levels(yield_series: str) -> tuple[pd.Series, pd.Series]:
    """Generate illustrative monthly observations without external access."""
    dates = pd.date_range("2013-12-31", "2024-12-31", freq="ME")
    rng = np.random.default_rng(2026)
    equity_moves = rng.normal(0.006, 0.043, len(dates))
    rate_noise = rng.normal(0.0, 0.11, len(dates))
    relationship = np.linspace(-3, 3, len(dates))
    if yield_series == "DGS2":
        rate_noise *= 1.3
        relationship *= -0.8
    equity = pd.Series(100 * np.cumprod(1 + equity_moves), index=dates)
    yields = pd.Series(4 + np.cumsum(relationship * equity_moves + rate_noise), index=dates)
    return equity, yields
