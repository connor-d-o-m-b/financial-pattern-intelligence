"""Check that selected-month explanations follow the same data as the charts."""
import json
from pathlib import Path
import shutil
import subprocess

import pytest


@pytest.fixture(scope="module")
def readings():
    if not shutil.which("node"):
        pytest.skip("Node is required for the chart explanation checks")
    script = """
    const fs = require('node:fs'), vm = require('node:vm');
    const source = name => fs.readFileSync('public/'+name+'.js', 'utf8');
    const data = JSON.parse(fs.readFileSync('public/series.json', 'utf8'));
    const context = vm.createContext({
      location:{protocol:'https:',hash:''},
      document:{getElementById:()=>({textContent:JSON.stringify(data)})}
    });
    vm.runInContext(source('model') + '\\n' + source('explain') + '\\n' +
      source('terminal').split("window.addEventListener('hashchange'")[0],context);
    const result = vm.runInContext(`(()=>{
      const ratesView=treasuryView(state.treasury);
      const marketShort=marketView({...state.market,year:2,w:6});
      const marketLong=marketView(state.market);
      const risk=riskView(state.risk);
      const equal=riskView({...state.risk,weights:[[0,0,100],[0,0,100]],from:10,to:10});
      const losses=riskView({...state.risk,mode:'Drawdown',rf:2.5,from:157,to:160});
      return {
        yields:[53,67,83].map(i=>ratesView.guide.reading(i)),
        windows:[marketLong.guide.reading(108),marketShort.guide.reading(0),
                 marketShort.guide.example(0), marketShort.guide.method],
        labels:[0.01,-0.29,0.31,-0.51].map(describeR),
        defaultRisk:[risk.guide.reading(216),risk.extra],
        equal:[equal.guide.reading(216),equal.extra],
        losses:[losses.guide.reading(57),losses.extra]
      }
    })()`,context);
    console.log(JSON.stringify(result));
    """
    return json.loads(subprocess.check_output(
        ["node", "-e", script], cwd=Path(__file__).resolve().parents[1]
    ))


def test_spread_sign_and_units(readings):
    low, flat, end = readings["yields"]
    assert "106 basis points below" in low and "−1.06 percentage points" in low
    assert "equal" in flat and "3.91% − 3.91%" in flat
    assert "71 basis points above" in end and "+0.71 percentage points" in end


def test_selected_market_window(readings):
    latest, first, example, method = readings["windows"]
    assert "Jan 2023 – Dec 2024" in latest and "+0.84" in latest
    assert "Jan 2014 – Jun 2014" in first
    assert "Jun 2014" in example and "5 months" in method
    for text, label in zip(readings["labels"], ["little", "weak negative", "moderate positive", "strong negative"]):
        assert label in text


def test_weights_and_recovery(readings):
    result, details = readings["defaultRisk"]
    assert "Portfolio B was $14.37 ahead" in result
    assert "102.80%" in details and "73 months" in details
    equal, cash = readings["equal"]
    assert "same balance" in equal and "102.80%" not in cash
    assert "In Nov 2007" in cash


def test_drawdown_and_shock_details(readings):
    text, details = readings["losses"]
    assert "23.23% below" in text and "Sep 2011" in text
    assert "2.5% annual risk-free" in details
    assert "Feb 2020 through May 2020" in details
    assert "$96.13" in details and "6.33%" in details
