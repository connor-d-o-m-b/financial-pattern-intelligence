from datetime import datetime, timezone
from pathlib import Path

import requests
from streamlit.testing.v1 import AppTest

from fpi import data

ROOT = Path(__file__).resolve().parents[1]


def test_dashboard_controls_and_findings(monkeypatch):
    fetched = []

    def from_fixture(series_id):
        fetched.append(series_id)
        name = "market.csv" if series_id == "SP500" else "yield.csv"
        raw = (ROOT / "tests" / "fixtures" / name).read_text().replace("DGS10", series_id)
        return data.Observations(
            series_id, data.parse_fred_csv(raw, series_id),
            datetime(2025, 1, 1, tzinfo=timezone.utc),
        )

    monkeypatch.setattr(data, "fetch_fred", from_fixture)
    app = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py")).run()
    next(widget for widget in app.radio if widget.label == "Market data").set_value("FRED historical data").run()
    assert not app.exception
    assert app.metric[0].value == "5"
    assert len(app.get("plotly_chart")) == 1
    assert len(app.get("download_button")) == 1
    assert any("Research Findings" in title.value for title in app.subheader)

    app.select_slider[0].set_value(("2024-01", "2024-03")).run()
    assert not app.exception
    assert app.metric[0].value == "3"
    assert app.metric[1].value == "+1.00"
    assert any("same direction" in node.value for node in app.markdown)

    app.selectbox[0].set_value("DGS2").run()
    assert not app.exception
    assert "DGS2" in fetched


def test_dashboard_retries_after_source_failure(monkeypatch):
    from streamlit import cache_data
    cache_data.clear()

    failed = False

    def fail_once(series_id):
        nonlocal failed
        if not failed:
            failed = True
            raise data.DataError(f"FRED could not supply {series_id}.")
        name = "market.csv" if series_id == "SP500" else "yield.csv"
        raw = (ROOT / "tests" / "fixtures" / name).read_text()
        return data.Observations(
            series_id, data.parse_fred_csv(raw, series_id),
            datetime(2025, 1, 1, tzinfo=timezone.utc),
        )

    monkeypatch.setattr(data, "fetch_fred", fail_once)
    app = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py")).run()
    next(widget for widget in app.radio if widget.label == "Market data").set_value("FRED historical data").run()
    assert not app.exception
    assert "FRED could not supply SP500" in app.error[0].value
    app.button[0].click().run()
    assert not app.exception
    assert not app.error
    assert app.metric[0].value == "5"



def test_both_workspaces_support_offline_demonstration(monkeypatch):
    def deny_network(*args, **kwargs):
        raise AssertionError("Offline demonstrations must not use FRED.")

    monkeypatch.setattr(requests, "get", deny_network)
    app = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py")).run()
    assert not app.exception
    assert len(app.get("plotly_chart")) == 2
    assert len(app.get("download_button")) == 1
    assert any("locally generated synthetic observations" in node.value for node in app.caption)
    app.selectbox[0].set_value("DGS2").run()
    assert not app.exception
    assert any("synthetic 2-year yield changes" in node.value for node in app.markdown)

    next(widget for widget in app.radio if widget.label == "Workspace").set_value("Portfolio Risk Intelligence").run()
    assert not app.exception
    assert len(app.get("plotly_chart")) == 3
    assert any("findings use invented observations" in node.value for node in app.caption)
