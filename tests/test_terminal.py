"""Reference checks between the lightweight website and the original Python model."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess

import numpy as np
import pandas as pd
import pytest

from fpi import portfolio as pf
from fpi.statistics import rolling_correlation, summarize

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
DATA = json.loads((PUBLIC / "series.json").read_text())


def test_static_data_matches_generators():
    fixture = runpy.run_path(str(PUBLIC / "prepare.py"))["simulated"]()
    for key, rows in fixture.items():
        assert [r[0] for r in rows] == [r[0] for r in DATA[key]]
        np.testing.assert_allclose([r[1:] for r in rows], [r[1:] for r in DATA[key]], atol=1e-11)


@pytest.fixture(scope="module")
def js():
    if not shutil.which("node"):
        pytest.skip("Node is required for JavaScript parity checks")
    code = """
    const m=require('./public/model.js'), d=require('./public/series.json');
    const y=d.rates.map(m.spread), risk=[[70,25,5],[40,50,10],[0,0,100],[55.5,44.5,0]];
    const result={y,streak:m.streak(y),portfolios:risk.map(w=>m.portfolio(d.assets,w,2.5))};
    for(const t of [2,10]) for(const n of [6,12,24,36,60])
      result[t+'-'+n]=m.market(d.market,t,n);
    console.log(JSON.stringify(result));
    """
    return json.loads(subprocess.check_output(["node", "-e", code], cwd=ROOT))


def test_curve(js):
    dates = pd.DatetimeIndex([r[0] for r in DATA["rates"]])
    assert dates.to_period("M").equals(pd.period_range("2019-01", "2025-12", freq="M"))
    assert (dates.days_in_month - dates.day).max() <= 4
    assert js["streak"] == {"best": 25, "start": 42, "end": 66}
    assert (min(js["y"]), max(js["y"]), js["y"][53], js["y"][67]) == (-106, 158, -106, 0)
    assert js["y"] == [round((r[5]-r[1])*100) for r in DATA["rates"]]


@pytest.mark.parametrize("tenor", [2, 10])
@pytest.mark.parametrize("window", [6, 12, 24, 36, 60])
def test_windows(js, tenor, window):
    df = pd.DataFrame(DATA["market"], columns=["month", "price_return", 10, 2])
    df["yield_change"] = df[tenor]
    result = js[f"{tenor}-{window}"]
    assert result["r"] == pytest.approx(summarize(df).coefficient)
    np.testing.assert_allclose(result["rolling"], rolling_correlation(df, window).dropna(), atol=1e-12)


@pytest.mark.parametrize("case,weights", list(enumerate([[70, 25, 5], [40, 50, 10], [0, 0, 100], [55.5, 44.5, 0]])))
def test_portfolios(js, case, weights):
    df = pd.DataFrame(DATA["assets"]).set_index(0)
    df.index = pd.PeriodIndex(df.index, freq="M")
    w = pf.allocation(dict(zip(df.columns, weights)))
    returns = pf.portfolio_returns(df, w)
    expected = pf.performance(returns, 0.025)
    result = js["portfolios"][case]
    for key, value in (("annual", expected.annual_return), ("vol", expected.volatility),
                       ("depth", expected.drawdown.depth), ("sharpe", expected.sharpe)):
        assert result[key] == pytest.approx(value, abs=1e-12)
    wealth = pf.growth(returns)
    for key in ("peak", "trough", "recovery"):
        month = getattr(expected.drawdown, key)
        assert result[key] == (wealth.index.get_loc(month) if month else -1)
    np.testing.assert_allclose(result["risk"], pf.risk_shares(df, w).reindex(df.columns, fill_value=0), atol=1e-12)
    np.testing.assert_allclose(result["wealth"], wealth, atol=1e-12)
    np.testing.assert_allclose(result["dd"], pf.drawdown_path(wealth), atol=1e-12)
