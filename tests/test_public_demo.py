from base64 import b64decode
import json
import re
from pathlib import Path
import subprocess
import sys

from streamlit.testing.v1 import AppTest

from fpi import data

ROOT = Path(__file__).resolve().parents[1]


def test_pages_artifact_uses_current_python_sources(tmp_path):
    subprocess.run(
        [sys.executable, str(ROOT / "public/build.py"), str(tmp_path)],
        check=True,
    )

    assert {path.name for path in tmp_path.iterdir()} == {
        "index.html", "classic.html", "preview.png", "app.json", ".nojekyll", "LICENSE",
    }
    index = (tmp_path / "classic.html").read_text(encoding="utf-8")
    dashboard = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert "Treasury study" in dashboard and "classic.html" in dashboard
    assert 'src="http' not in dashboard and "fetch(" not in dashboard
    assert len(dashboard.encode()) < 100_000
    for filename in ("model.js", "terminal.js", "explain.js", "lessons.js", "share.js", "series.json", "terminal.css"):
        assert (ROOT / "public" / filename).read_text(encoding="utf-8") in dashboard
    assert 'FPI_PUBLIC_DEMO: "1"' in index
    assert 'fetch("./app.json")' in index
    # The demo never calls FRED, so it must not download requests and its dependencies.
    assert re.search(r'requirements: \[([^\]]*)\]', index)[1] == '"pandas", "plotly==6.9.0", "tzdata"'
    files = json.loads((tmp_path / "app.json").read_text())
    assert files["streamlit_app.py"] == (ROOT / "app/streamlit_app.py").read_text()
    assert set(files) == {
        "streamlit_app.py",
        ".streamlit/config.toml",
        *(f"fpi/{path.name}" for path in (ROOT / "src/fpi").glob("*.py")),
    }
    for name in files:
        if name.startswith("fpi/"):
            assert files[name] == (ROOT / "src" / name).read_text()


def test_public_demo_only_exposes_synthetic_workflows(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Public demo attempted to retrieve live market data")

    monkeypatch.setenv("FPI_PUBLIC_DEMO", "1")
    monkeypatch.setattr(data, "fetch_fred", forbidden)
    app = AppTest.from_file(str(ROOT / "app/streamlit_app.py")).run()
    assert not app.exception
    assert [r.label for r in app.radio] == ["Workspace", "Yield series", "Trailing window"]
    assert [metric.value for metric in app.metric] == ["132", "+0.17", "+0.84"]
    buttons = [node.value for node in app.get("html") if "data-fpi-report" in node.value]
    report = b64decode(re.search('data-fpi-report="([^"]+)"', buttons[0])[1]).decode()
    assert "locally generated synthetic observations" in report
    assert "r = +0.84" in report
    assert "positive r here means stock and Treasury prices tended" in report
    findings = [node.value for node in app.markdown if "paired months" in node.value]
    assert len(findings) == 2
    assert "weak tendency to move in the same direction" in findings[0]
    assert "strong tendency to move in the same direction" in findings[1]
    assert all(finding in report for finding in findings)
    assert not app.get("download_button")

    app.radio[0].set_value("Portfolio Risk Intelligence").run()
    assert not app.exception
    assert [r.label for r in app.radio] == ["Workspace"]
    assert not app.get("file_uploader")
    assert len(app.get("plotly_chart")) == 3
    assert app.table[0].value.loc["Maximum drawdown"].tolist() == ["-23.23%", "-17.49%"]
    stress = [t.value for t in app.table if "Cumulative return" in t.value.index]
    assert [t.loc["Cumulative return"].tolist() for t in stress[:2]] == [["-14.89%", "-10.90%"], ["-3.87%", "-1.38%"]]
    assert [t.loc["Maximum drawdown"].tolist() for t in stress[:2]] == [["-16.54%", "-10.90%"], ["-6.33%", "-4.34%"]]
    assert any("lowered by 11 percentage points" in node.value and "by 2. The magnitudes" in node.value
               and "not historical market performance" in node.value
               for node in app.get("html"))
