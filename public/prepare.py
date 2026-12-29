"""Refresh deterministic data. Pass a folder of Treasury annual CSVs to rebuild the study."""
import csv
from datetime import date, datetime
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))


def treasury(folder):
    rows = {}
    for year in range(2019, 2026):
        with (folder / f"{year}.csv").open(encoding="utf-8-sig", newline="") as f:
            for line in csv.DictReader(f):
                d = datetime.strptime(line["Date"], "%m/%d/%Y").date()
                assert d.year == year
                if d in rows:
                    raise ValueError(f"Duplicate date {d}")
                rows[d] = [float(line[f"{k} Yr"]) for k in (2, 3, 5, 7, 10, 20, 30)]
    final = {d.strftime("%Y-%m"): d for d in sorted(rows)}
    assert len(final) == 84
    return [[d.isoformat(), *rows[d]] for d in final.values()]


def simulated():
    from fpi.alignment import align_monthly
    from fpi.data import synthetic_market_levels
    from fpi.portfolio_data import demo_levels, common_returns

    def market(series):
        return align_monthly(*synthetic_market_levels(series), date(2025, 1, 1)).iloc[1:]
    ten, two = market("DGS10"), market("DGS2")
    assert ten.price_return.equals(two.price_return) and two.index.equals(ten.index)
    levels = demo_levels()
    assets = common_returns(levels, list(levels.columns)).returns
    return dict(market=[[str(i), r.price_return, r.yield_change, two.loc[i, "yield_change"]]
                        for i, r in ten.iterrows()],
                assets=[[str(i), *r] for i, r in assets.iterrows()])


if __name__ == "__main__":
    values = simulated()
    if len(sys.argv) == 2:
        values["rates"] = treasury(Path(sys.argv[1]))
    else:
        values["rates"] = json.loads((HERE / "series.json").read_text())["rates"]
    (HERE / "series.json").write_text(json.dumps(values, allow_nan=False, separators=(",", ":")), encoding="utf-8")
