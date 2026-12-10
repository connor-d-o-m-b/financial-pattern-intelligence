# Milestone 1 methodology

The default Market Research demo generates invented equity and yield levels locally. It uses the same alignment and correlation calculations as the optional FRED historical view. Charts, findings, and the exported summary identify the demo as synthetic.

## From daily observations to monthly pairs

FRED supplies the S&P 500 closing index and the 2- and 10-year Treasury constant maturity yields. FRED's S&P 500 series has limited rolling daily coverage. The app derives the overlap from the observations it actually receives and displays the earliest and latest months with a valid pair of changes. FRED can update the available span.

For each completed calendar month and each series, choose the latest valid observation on or within seven calendar days of month-end. This allows different market and Treasury holidays and filters out stale levels. Seven days is a coverage heuristic and may retain a month with missing final trading sessions. The plots expose the actual dates used for each change. A missing month produces a gap and prevents a valid change across that gap. The current New York calendar month is excluded.

- **S&P 500 price return (%)** equals 100 × (this month's closing index ÷ the previous month's closing index − 1). A move from 100 to 110 is a 10% price return. The closing index excludes dividends.
- **Treasury yield change (bp)** equals 100 × (this month's yield in percent − the previous month's yield in percent). A move from 4.00% to 4.25% is 25 basis points. Yield changes measure changes in interest rates.

Changes are rounded to ten decimal places in their displayed units before analysis to remove floating-point noise from mathematically constant changes. Changes can use an observed preceding month outside the selected display range. Rolling windows use only months inside the selected range. This keeps the displayed sample and the rolling analysis consistent.

Sources [SP500](https://fred.stlouisfed.org/series/SP500) · [DGS2](https://fred.stlouisfed.org/series/DGS2) · [DGS10](https://fred.stlouisfed.org/series/DGS10)

## Pearson correlation

Pearson r divides covariance by the product of the two standard deviations. Scaling by standard deviation makes it possible to compare movements measured in different units. The coefficient ranges from −1 to +1 and describes linear association within the sample.

The period summary uses all complete pairs in the selected dates. Each rolling estimate uses a trailing interval of contiguous calendar months ending at the charted month. It requires a complete pair in every month. Both calculations require at least three pairs and variation in both series. The findings use descriptive language based on the displayed coefficient, which is rounded to two decimal places. The underlying calculation retains its full precision.

| Displayed \|r\| | Finding |
|---|---|
| Below 0.10 | Little linear association |
| 0.10 to 0.29 | Weak tendency to move in the same or opposite directions |
| 0.30 to 0.49 | Moderate tendency |
| 0.50 or above | Strong tendency |

The sign needs care. The app correlates stock price returns with yield changes, not with bond returns. Treasury prices fall when yields rise, so a positive r means stock and Treasury prices tended to move in opposite directions, and a negative r means they tended to move together. The approximate link between yield and price changes depends on duration, so r on yield changes is not the same as r on bond returns.

The cutoffs follow Cohen's conventional 0.10, 0.30, and 0.50 effect-size levels from the behavioral sciences. They are descriptive conventions chosen for this application, not universal or finance-specific standards, and other researchers use different cutoffs. Classifying the rounded value keeps the wording consistent with the number shown. Python's rounding uses the binary value, so for example 0.495 displays as +0.49 and is classified as moderate. These cutoffs are display conventions, with no claim of statistical significance. A short window can produce a strong coefficient by chance.

The square of the coefficient, r², equals the proportion of sample variation explained by the fitted line in a simple linear regression with an intercept. For example, r = 0.17 gives r² ≈ 0.03 and r = 0.84 gives r² ≈ 0.71. r² describes in-sample fit. It does not establish causation, predictive reliability, or investment effectiveness. Correlation alone does not determine whether an asset is an effective portfolio hedge. Volatility, allocations, drawdowns, and changing market conditions also matter.

Adjacent rolling windows share many observations. Changes in their coefficients can reflect the observations entering and leaving each window. Correlation does not establish causation. These exploratory calculations carry no p-values, confidence intervals, or out-of-sample validation.

## Timing and provenance

The app stores source and retrieval timestamp alongside the downloaded series. FRED's public CSV contains the current history with observation dates. The estimates use trailing observations and preserve gaps, but the data lack release timestamps and historical vintages. This milestone supports retrospective analysis. A real-time backtest would need to align actual release dates and historical vintages.
