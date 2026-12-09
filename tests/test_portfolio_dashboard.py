from pathlib import Path

import streamlit as st
from streamlit.testing.v1 import AppTest

from fpi import data

ROOT = Path(__file__).resolve().parents[1]


def open_portfolio(monkeypatch):
    st.cache_data.clear()

    def offline(series_id):
        raise data.DataError(f"{series_id} is offline in this test.")

    monkeypatch.setattr(data, "fetch_fred", offline)
    app = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py")).run()
    app.radio[0].set_value("Portfolio Risk Intelligence").run()
    assert not app.exception
    return app


def test_demo_comparison_validation_and_controls(monkeypatch):
    app = open_portfolio(monkeypatch)
    assert app.tabs[0].label == "Comparison"
    assert app.tabs[1].label == "Diversification"
    assert app.tabs[2].label == "Stress testing"
    assert len(app.get("plotly_chart")) == 3
    assert any("findings use invented" in item.value for item in app.caption)
    original = app.dataframe[0].value.loc["Sharpe ratio", "Portfolio A"]

    risk_free = next(widget for widget in app.number_input if widget.label == "Annual risk-free rate (%)")
    risk_free.set_value(5.0).run()
    assert float(app.dataframe[0].value.loc["Sharpe ratio", "Portfolio A"]) < float(original)

    app.number_input(key="portfolio-Synthetic demo-0-Equity fund").set_value(50.0).run()
    assert any("totaling 100%" in item.value for item in app.warning)
    assert not app.dataframe
    app.number_input(key="portfolio-Synthetic demo-0-Bond fund").set_value(45.0).run()
    assert not app.exception
    assert any("allocated 50.0%" in item.value for item in app.markdown)


def test_uploaded_returns_and_identical_stress_months(monkeypatch):
    app = open_portfolio(monkeypatch)
    next(widget for widget in app.radio if widget.label == "Total-return data").set_value("Import total-return CSV").run()
    fixture = (ROOT / "tests" / "fixtures" / "total_return_levels.csv").read_bytes()
    app.file_uploader[0].set_value(("fixture.csv", fixture, "text/csv"))
    app.text_input[0].set_value("Synthetic fixture, 2024-08-31").run()
    assert not app.exception

    app.number_input(key="portfolio-Import total-return CSV-1-Equity").set_value(0.0)
    app.number_input(key="portfolio-Import total-return CSV-1-Bond").set_value(100.0).run()
    assert not app.exception
    assert any("2024-02 to 2024-04" in item.value for item in app.caption)
    assert any("2 months lacked a complete shared return" in item.value for item in app.warning)
    assert any("User-reported source" in item.value for item in app.caption)
    app.select_slider[1].set_value(("2024-02", "2024-03")).run()

    stress = app.dataframe[-1].value
    assert any("Custom period** · 2024-02 to 2024-03" in item.value for item in app.markdown)
    assert stress.loc["Cumulative return", "Portfolio A"] == "-1.00%"
    assert stress.loc["Cumulative return", "Portfolio B"] == "5.00%"
    assert sum(item.value == "Outside shared coverage." for item in app.caption) == 3
