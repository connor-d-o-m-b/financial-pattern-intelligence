import numpy as np
import pandas as pd
import pytest

from fpi.portfolio_data import DEMO_BOND_SHOCK, DEMO_EQUITY_SHOCK, DEMO_SHOCK_MONTHS, demo_levels

SHOCKED = pd.PeriodIndex(["2008-09", "2008-10", "2020-03"], freq="M")


def returns(levels):
    """Recover each month's return, including the first month's return from the 100 starting value."""
    return pd.concat([levels.iloc[:1] / 100, levels]).pct_change().iloc[1:]


def test_demo_shocks_hit_exactly_the_intended_months():
    assert pd.PeriodIndex(DEMO_SHOCK_MONTHS, freq="M").equals(SHOCKED)
    difference = returns(demo_levels()) - returns(demo_levels(shock_months=()))
    hit = difference.index[(difference.abs() > 1e-12).any(axis=1)]
    assert hit.equals(SHOCKED)
    assert np.allclose(difference.loc[SHOCKED, "Equity fund"], DEMO_EQUITY_SHOCK, rtol=0, atol=1e-12)
    assert np.allclose(difference.loc[SHOCKED, "Bond fund"], DEMO_BOND_SHOCK, rtol=0, atol=1e-12)
    assert np.allclose(difference["Cash proxy"], 0, rtol=0, atol=1e-12)
    assert np.allclose(difference.drop(SHOCKED), 0, rtol=0, atol=1e-12)
    assert DEMO_EQUITY_SHOCK == -0.11 and DEMO_BOND_SHOCK == -0.02


def test_demo_shock_months_are_matched_as_periods_not_strings():
    # The original defect: PeriodIndex.isin() with plain strings matched no months under the installed pandas.
    with pytest.raises(ValueError, match="inside the demo period"):
        demo_levels(shock_months=("2030-01",))
    one = returns(demo_levels(shock_months=("2008-09",))) - returns(demo_levels(shock_months=()))
    assert one.index[(one.abs() > 1e-12).any(axis=1)].equals(SHOCKED[:1])


def test_demo_levels_are_deterministic():
    first, second = demo_levels(), demo_levels()
    pd.testing.assert_frame_equal(first, second, check_exact=True)
    assert first.index.equals(pd.period_range("2006-12", "2024-12", freq="M", name="month"))
    assert list(first.columns) == ["Equity fund", "Bond fund", "Cash proxy"]
