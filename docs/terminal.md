# Financial Pattern Intelligence

## Walkthrough

1. Open the Treasury study. June 2023 shows a 4.87% two-year yield and 3.81% ten-year yield. Subtract the shorter yield from the longer yield and multiply the percentage-point difference by 100 to get −106 basis points.
2. Drag the month slider to August 2024. Both yields were 3.91%. The spread had been below zero at 25 consecutive month-ends, from July 2022 through July 2024. This says nothing about every intervening day.
3. Open Market research. The equity series and yields in this workspace are simulated. The 132-month correlation of +0.17 differs from the last 24 months at +0.84 because the generator changes the relationship over time. Short windows also have more sampling noise.
4. Open Portfolio risk. Compare the two drawdown paths, then change the weights and repeat a stress window. Both portfolios use the same invented fund returns. The assumptions in [portfolio methodology](portfolio-methodology.md) apply. No forecasts or recommendations are made.

## Source and coverage

The [U.S. Treasury daily par yield curve rates](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve) provide nominal constant-maturity yields. The [public federal catalog entry](https://catalog.data.gov/dataset/daily-treasury-yield-curve-dates) describes the data. The dashboard uses numeric observations with attribution, without government branding or endorsement. The seven series are par yields at 2, 3, 5, 7, 10, 20 and 30 years. Treasury changed interpolation methods on December 6, 2021. The fixed 2019–2025 sample uses the last published business day in each calendar month. Values are annual percentage rates. The yield spread does not measure total bond returns.

The historical study has no network calls. To reproduce it, save the seven annual CSVs as 2019.csv through 2025.csv using the following Treasury pattern with YEAR replaced in both places.

```text
https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/YEAR/all?type=daily_treasury_yield_curve&field_tdr_date_value=YEAR&page&_format=csv
```

Run `python public/prepare.py PATH_TO_CSV_FOLDER` with the project dependencies installed. Without an argument the script regenerates only the simulated observations. It uses the same Python generators as Streamlit. Keep the checked-in snapshot and tests in sync.

## Build and verify

The standalone build needs Python 3.11+ and the standard library. Run `python public/build.py _site`. Open the resulting index.html directly or serve the directory with `python -m http.server 8765 --bind 127.0.0.1 --directory _site`. The classic link appears when served. The public build contains no private or user-uploaded data.

Install the Python test dependencies as described in the README and use Node.js 18+ for the browser math cross-checks. Run `python -m pytest -q`. The comparisons cover both tenors at five window lengths, every rolling value, default and custom allocations, compounding, risk shares, drawdowns and recovery dates. The original Streamlit workflows remain available for local FRED retrieval and CSV imports.

The existing GitHub Pages workflow packages both versions. Its manual publish job is restricted to the main branch. The original application remains available at classic.html. To revert, restore the previous build entry point and rerun the workflow.
