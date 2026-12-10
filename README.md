# Financial Pattern Intelligence

A free Streamlit application for financial research. **Market Research** explores how monthly equity price returns and interest-rate changes moved together. **Portfolio Risk Intelligence** compares how two hypothetical allocations took risk over the same period.

![Financial Pattern Intelligence dashboard showing the date controls, research findings, and rolling correlation](docs/dashboard.png)

*The screenshot uses synthetic observations to illustrate the interface.*

## Investment research use

Use Market Research to see whether the relationship between equity returns and rates changed across trailing windows, then export the methods, data coverage, and results for a research note. Use Portfolio Risk Intelligence to compare two proposed allocations and explain which holdings drove risk, how far each portfolio fell, and how long it took to recover. Results are historical and descriptive. They do not establish cause and effect, forecast returns, or provide investment recommendations.

## Free to develop, run, and demonstrate

Both workspaces open with locally generated synthetic data. After installing the free project dependencies, you can run and demonstrate the core workflows offline. No subscription, commercial data provider, paid hosting, or purchased API key is required. New data sources require a no-cost access and licensing review and explicit approval before integration. See the [no-cost data source review](docs/portfolio-data-provider-review.md).

## Run locally

Use Python 3.11 or newer. Open a terminal in the repository root before running these commands.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
python -m streamlit run app/streamlit_app.py
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`. Only the optional **FRED historical data** mode needs internet access. No API key or client information is required. If FRED is temporarily unavailable, use **Retry**. The app caches successful responses for one hour and shows each retrieval time.

## Sample analysis

1. Start in **Synthetic demo** and keep the default 24-month window. For personal research with live inputs, choose **FRED historical data** and select the 10-year Treasury yield.
2. Compare the selected-period correlation with the latest eligible rolling correlation. The findings panel shows the actual paired dates and number of observations used. A positive r means stock prices tended to rise when yields rose, which means stock and Treasury prices tended to move in opposite directions.
3. Switch to the 2-year yield or change the window. Check how those choices change the values and the periods they describe.
4. Hover over the charts to inspect the observation dates and each correlation window.
5. Download the research summary to save the settings, results, sources, and limitations together.

See the [calculation and data notes](docs/methodology.md), [development roadmap](docs/roadmap.md), and [demo guide](docs/demo-guide.md).

## Portfolio Risk Intelligence

Select **Portfolio Risk Intelligence** at the top of the app. Start with the synthetic demo or import monthly, dividend-reinvested total-return levels that you have permission to use. Set two long-only allocations totaling 100% each. Weights reset at the prior month-end, and both portfolios use the same continuous return sample. The app reports any coverage exclusions. Compare return and risk, inspect concentration and risk contribution, and replay both over the same stress windows. The [portfolio methodology](docs/portfolio-methodology.md) documents the CSV format, data sourcing, rebalancing, and limitations. See the [data provider review](docs/portfolio-data-provider-review.md) for licensing and API options.

See [Free public demo](docs/public-demo.md) for the synthetic-only browser build and GitHub Pages workflow.

## Test locally

```sh
python -m pytest -q
```

Tests use small synthetic CSV fixtures and a hand-calculated Pearson example. They cover alignment, missing observations, malformed responses, timeouts, and dashboard interactions. GitHub Actions runs the suite without a live FRED connection.

## Project structure

| Path | Purpose |
|---|---|
| `src/fpi/data.py` | FRED retrieval, validation, and provenance |
| `src/fpi/alignment.py` | Month-end sampling and monthly changes |
| `src/fpi/statistics.py` | Pearson summaries, trailing windows, and findings |
| `app/` | Streamlit and Plotly presentation |
| `tests/` | Fixture-based calculation and dashboard tests |
| `docs/` | Methodology and roadmap |

## License and data rights

The [MIT License](LICENSE) covers the application code. The included test fixtures and demo image use synthetic observations. The dashboard retrieves source observations at runtime for local research.

- FRED lists the S&P 500 series as copyrighted with pre-approval required. Review the provider terms and obtain permission for uses beyond personal use, including reproduction or redistribution. [FRED SP500 series notes](https://fred.stlouisfed.org/series/SP500) · [FRED terms](https://fred.stlouisfed.org/legal/)
- FRED labels the two Treasury series public domain with citation requested. Cite the Board of Governors of the Federal Reserve System and FRED when using these observations. [FRED DGS2](https://fred.stlouisfed.org/series/DGS2) · [FRED DGS10](https://fred.stlouisfed.org/series/DGS10)
