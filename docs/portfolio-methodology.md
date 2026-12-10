# Portfolio Risk Intelligence

Compare two hypothetical long-only allocations over one common monthly sample. The dashboard supports portfolio-review questions about risk, concentration, and behavior during specific periods. Historical scenarios describe what the model would have calculated for the selected allocations. They provide no forecast.

## Data source recommendations

See the [provider comparison](portfolio-data-provider-review.md) for API availability, published costs, coverage, and usage terms.

- **ETF or fund research.** Use an authorized source with no-cost access for the intended use. Verify that distributions and splits are applied, and confirm whether the series reflects NAV, trading prices, expenses, and the intended currency. If an adjusted level already accounts for distributions, adding dividends separately would double count them.
- **Historical method research.** Kenneth French's Data Library provides monthly industry portfolio returns from CRSP, including distributions for the standard series. Its current CIZ methodology compounds daily returns with dividends reinvested at ex-dates. Use the monthly value-weighted table from the standard dataset if appropriate, and check the usage rights for your setting. These are hypothetical industry research portfolios. Convert validated decimal returns to a total-return index by compounding from a starting value of 100. Treat the source's missing-value codes as gaps. [French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)
- **Milestone 1 FRED S&P 500.** The FRED series measures price changes and excludes dividends. S&P Dow Jones Indices also requires pre-approval for reproduction. Use it only for its documented Milestone 1 purpose and under the applicable data terms. [FRED SP500](https://fred.stlouisfed.org/series/SP500)

The repository includes synthetic test observations and generates the built-in sample in memory. Access to a vendor's download does not grant redistribution rights. The module reads user-provided files without a vendor connection and does not save uploaded market data to the repository. Use asset-level data only and keep names, accounts, and actual client holdings out of the application. The app labels the built-in demo as synthetic in the results and labels uploaded data with its user-reported source. It validates structure, levels, and coverage. The provider and the person importing data are responsible for the accuracy of the adjustment and the usage rights.

## Import format and coverage

Provide a UTF-8 CSV with a `month` header, unique asset names, and one row per completed month. Values are positive, finite total-return levels in a consistent currency. The example below is synthetic. Record the vendor and as-of date in the interface.

```csv
month,Equity index,Bond index
2024-01,100,100
2024-02,105,101
2024-03,103,102
```

A monthly return is the current level divided by the previous calendar month's level minus one. Missing months and blank levels invalidate changes on either side of a missing observation. The app uses the longest contiguous run of complete returns across all assets held by either portfolio and favors the more recent run when lengths tie. Date and scenario controls operate within that shared coverage. The dashboard discloses months lost to incomplete pairs and complete months outside the chosen run. A month with a missing level can invalidate its own return and the next month's return. The first input level is a baseline and is excluded from the exclusion counts. The importer rejects the current and future calendar months using New York dates. It cannot verify the actual trading timestamp behind a monthly label. There is no backfill, interpolation, implicit zero return, or use of a price-only series as a fallback. A zero-weight asset does not constrain coverage.

## Return, volatility, and drawdown

- **Monthly portfolio return.** Multiply each asset's monthly total return by its target weight and sum the results. The model restores target weights at the previous month's closing valuation before any of the new month's return accrues. For example, the February return is earned from the January close to the February close using weights set at the January close. At the February close, the model marks wealth using February's returns and then resets weights for March. The same rule applies at the initial valuation and every scenario boundary. It models close-to-close returns, with no separate opening-price execution. It assumes no transaction costs, taxes, or external cash flows. It also assumes no fees beyond those reflected in the source series.
- **Annualized return.** Compound the monthly growth factors and raise the result to the power of 12 divided by the number of months, then subtract one. Annualization over a short period can amplify a brief move.
- **Annualized volatility.** Multiply sample monthly return standard deviation by the square root of 12. This conventional scaling does not account for serial correlation.
- **Sharpe ratio.** Divide mean monthly excess return by sample monthly standard deviation, then multiply by the square root of 12. The input is a constant effective annual risk-free rate, defaulting to 0%. Convert it to a monthly rate with `(1 + annual rate)^(1/12) − 1`. Monthly sample standard deviations at or below 10⁻¹⁴ in decimal return units are treated as zero to suppress numerical roundoff. Sharpe, variance shares, or asset correlations are undefined where their required variance is effectively zero. This method does not use a historical Treasury-bill series.
- **Drawdown and recovery.** Divide month-end wealth by its running peak and subtract one. The starting balance counts as the first peak. For the deepest decline, measure completed months from its trough to the first month-end that regains the prior peak. Display an unrecovered trough if the sample ends first. Monthly levels can miss deeper losses within a month.

## Diversification and stress

Pearson correlations use the same monthly return sample as the two portfolios. Correlations are undefined for constant series and can change across time. Concentration is the sum of squared allocation weights. Its inverse is the number of equally weighted holdings with the same concentration. These measures describe asset weights and cannot identify underlying overlap between funds.

The signed share of portfolio variance contributed by asset *i* is `weight_i × (covariance matrix × weights)_i / portfolio variance`. Shares usually sum to 100%, and negative shares can reflect diversification in the observed sample. Variance shares are undefined if the portfolio variance is effectively zero. This is statistical attribution under the monthly target-weight model.

For each stress scenario, both portfolios receive the same inclusive month interval. Cumulative returns compound over that interval, and drawdowns reset from the value immediately before the first scenario month. An incomplete scenario is marked outside coverage for both. The built-in synthetic demo uses invented returns with deliberately introduced shocks. In 2008-09, 2008-10, and 2020-03 the equity fund's monthly return is lowered by 11 percentage points and the bond fund's by 2. Its two labeled windows span those months. The shock sizes and dates are illustrative. The results are not historical market performance, do not describe the 2008 financial crisis or the 2020 market decline, and are not forecasts.

## Architecture

The ingestion module validates total-return levels and constructs the common sample. The portfolio module calculates performance, concentration, variance contributions, and scenario results without any dependency on Streamlit. The dashboard uses both modules for the editor, findings, and plots. Fixture tests cover independently calculated metrics and dashboard interactions. Additional licensed data adapters can return the same monthly total-return level format.
