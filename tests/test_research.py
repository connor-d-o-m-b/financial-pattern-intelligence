from datetime import date
from pathlib import Path

import pandas as pd
import pytest
import requests

from fpi.alignment import align_monthly
from fpi.data import DataError, fetch_fred, parse_fred_csv
from fpi.statistics import Correlation, interpret, rolling_correlation, summarize

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def monthly():
    prices = parse_fred_csv((FIXTURES / "market.csv").read_text(), "SP500")
    yields = parse_fred_csv((FIXTURES / "yield.csv").read_text(), "DGS10")
    return align_monthly(prices, yields, date(2024, 7, 31))


def test_monthly_changes_and_observation_dates(monthly):
    assert list(monthly.index.astype(str)) == [
        "2023-12", "2024-01", "2024-02", "2024-03", "2024-04", "2024-05", "2024-06",
    ]
    january = monthly.loc["2024-01"]
    assert january.price_date == pd.Timestamp("2024-01-31")
    assert january.yield_date == pd.Timestamp("2024-01-30")
    assert january.price_return == pytest.approx(10)
    assert january.yield_change == pytest.approx(10)
    assert monthly.loc["2024-04":"2024-05", "price_return"].isna().all()
    assert monthly.loc["2024-06", "price_return"] == pytest.approx(10)


def test_trailing_window_requires_complete_pairing(monthly):
    correlation = rolling_correlation(monthly, 3)
    assert correlation.dropna().index.tolist() == [pd.Period("2024-03")]
    assert correlation.loc["2024-03"] == pytest.approx(1)


def test_independently_calculated_pearson():
    # Centered vectors are [-1, 0, 1] and [-1, 1, 0].
    # Their dot product is 1 and the product of their lengths is 2.
    data = pd.DataFrame(
        {"price_return": [1, 2, 3], "yield_change": [1, 3, 2]},
        index=pd.period_range("2024-01", periods=3, freq="M"),
    )
    result = summarize(data)
    assert result.count == 3
    assert result.coefficient == pytest.approx(0.5)
    assert "same direction" in interpret(result, "Sample")
    assert summarize(data.assign(yield_change=4)).coefficient is None
    assert "opposite directions" in interpret(summarize(data.assign(yield_change=-data.yield_change)), "Sample")
    assert "little linear association" in interpret(summarize(data.assign(yield_change=[1, 3, 1])), "Sample")


@pytest.mark.parametrize("payload", [
    "bad response",
    "observation_date,SP500\n2024-01-01,.",
    "observation_date,SP500\n2024-01-01,0",
    "observation_date,SP500\n2024-01-01,1\n2024-01-01,2",
])
def test_invalid_source_data(payload):
    with pytest.raises(DataError):
        parse_fred_csv(payload, "SP500")


def test_source_timeout(monkeypatch):
    def timeout(*args, **kwargs):
        raise requests.Timeout

    monkeypatch.setattr(requests, "get", timeout)
    with pytest.raises(DataError, match="SP500"):
        fetch_fred("SP500")


def test_excludes_stale_nonoverlapping_levels():
    prices = pd.Series([100, 110], index=pd.to_datetime(["2024-01-10", "2024-02-29"]))
    yields = pd.Series([4], index=pd.to_datetime(["2024-01-31"]))
    assert align_monthly(prices, yields, date(2024, 3, 1)).empty


def test_constant_yield_changes_do_not_create_a_correlation():
    dates = pd.date_range("2024-01-31", periods=5, freq="ME")
    prices = pd.Series([100, 101, 99, 105, 110], index=dates)
    yields = pd.Series([4.1, 4.2, 4.3, 4.4, 4.5], index=dates)
    monthly = align_monthly(prices, yields, date(2024, 6, 1))
    assert monthly.yield_change.dropna().tolist() == [10.0] * 4
    assert summarize(monthly).coefficient is None
    assert rolling_correlation(monthly, 3).isna().all()


def test_rolling_uses_only_the_trailing_window():
    data = pd.DataFrame(
        {"price_return": [1, 2, 3, 4], "yield_change": [1, 2, 3, 0]},
        index=pd.period_range("2024-01", periods=4, freq="M"),
    )
    rolling = rolling_correlation(data, 3)
    assert rolling.iloc[:2].isna().all()
    assert rolling.iloc[2] == pytest.approx(1)
    # Centered vectors in the final window are [-1, 0, 1] and [1/3, 4/3, -5/3].
    assert rolling.iloc[3] == pytest.approx(-2 / (28 / 3) ** 0.5)



SAME, OPPOSITE = "the same direction", "opposite directions"


@pytest.mark.parametrize(("raw", "display", "classification"), [
    (0.0, "0.00", "showed little linear association"),
    (-0.0049, "0.00", "showed little linear association"),
    (0.0949, "+0.09", "showed little linear association"),
    (-0.0949, "-0.09", "showed little linear association"),
    # 0.10 boundary: values that round up to 0.10 become weak.
    (0.099, "+0.10", f"weak tendency to move in {SAME}"),
    (-0.099, "-0.10", f"weak tendency to move in {OPPOSITE}"),
    (0.10, "+0.10", f"weak tendency to move in {SAME}"),
    (-0.10, "-0.10", f"weak tendency to move in {OPPOSITE}"),
    # 0.30 boundary. 0.295 is stored just below 0.295 and displays as 0.29.
    (0.2949, "+0.29", f"weak tendency to move in {SAME}"),
    (0.295, "+0.29", f"weak tendency to move in {SAME}"),
    (-0.295, "-0.29", f"weak tendency to move in {OPPOSITE}"),
    (0.2951, "+0.30", f"moderate tendency to move in {SAME}"),
    (-0.2951, "-0.30", f"moderate tendency to move in {OPPOSITE}"),
    (0.30, "+0.30", f"moderate tendency to move in {SAME}"),
    (-0.30, "-0.30", f"moderate tendency to move in {OPPOSITE}"),
    # 0.50 boundary. 0.495 is stored just below 0.495 and displays as 0.49.
    (0.4949, "+0.49", f"moderate tendency to move in {SAME}"),
    (0.495, "+0.49", f"moderate tendency to move in {SAME}"),
    (-0.495, "-0.49", f"moderate tendency to move in {OPPOSITE}"),
    (0.4951, "+0.50", f"strong tendency to move in {SAME}"),
    (-0.4951, "-0.50", f"strong tendency to move in {OPPOSITE}"),
    (0.50, "+0.50", f"strong tendency to move in {SAME}"),
    (-0.50, "-0.50", f"strong tendency to move in {OPPOSITE}"),
    (1.0, "+1.00", f"strong tendency to move in {SAME}"),
    (-1.0, "-1.00", f"strong tendency to move in {OPPOSITE}"),
])
def test_correlation_finding_classifies_the_displayed_coefficient(raw, display, classification):
    result = Correlation(raw, 12, pd.Period("2024-01"), pd.Period("2024-12"))
    finding = interpret(result, "Sample")
    assert f"r = {display}," in finding
    assert classification in finding
    assert sum(level in finding for level in ("little", "weak", "moderate", "strong")) == 1
