# Demo guide

For the new homepage, start with the [Treasury walkthrough](terminal.md). The script below covers the two synthetic workspaces in the original Python demo.

A five-minute walkthrough of the public demo and the questions it tends to raise. Every figure below comes from the synthetic defaults. Change a setting and the numbers change with it.

## Five-minute script

### Opening (30 seconds)

"Thanks for the time. I'm interested in wealth management, and I wanted to understand how analysts actually measure risk, so I built a small research tool to practise. It has two parts. Market Research looks at how stock returns and Treasury yields have moved together. Portfolio Risk Intelligence compares two hypothetical allocations. Everything you'll see today runs on synthetic data I generated, so the numbers show how the tool works. They aren't claims about real markets, and none of it is a recommendation."

### Market Research (90 seconds)

*Open Market Research. Leave the defaults: synthetic 10-year yield, 24-month window.*

"On the left I pick a Treasury maturity, the 10-year or the 2-year, and a trailing window. The tool lines up month-end stock price returns with the change in the yield, in basis points, and measures Pearson correlation.

Across the whole period, r is +0.17, which is weak. But over the latest 24 months it's +0.84, which is strong. That gap is the point of the page. One full-period number hides how much the relationship moves.

*Point at the rolling chart.*

Each point is the correlation for the 24 months ending that month. In this synthetic series it starts near −0.5 and drifts up past +0.5.

One thing I had to get right is the sign. This compares stocks with yields, not bond prices. Bond prices fall when yields rise, so a positive number here means stocks and Treasuries were moving in *opposite* directions. That's the case where bonds tended to cushion equity moves. When it's negative, they were falling together.

*Switch to 12 months, then back.*

Shorter windows react faster but they're noisier. A strong number from 12 months can happen by chance, so I treat it as a description, not a signal. The findings panel gives the exact dates and the number of months behind each figure, and the summary downloads as a text file."

### Portfolio Risk Intelligence (120 seconds)

*Open Portfolio Risk Intelligence.*

"Here I compare two hypothetical allocations. A is 70% equity, 25% bonds and 5% cash. B is 40, 50 and 10. Both rebalance monthly.

*Point at the executive overview.*

In this invented sample, A, the higher-equity mix, ended with the lower return, 1.80% a year against 2.36%, and more volatility, 8.97% against 5.14%. So B's Sharpe ratio, its return per unit of volatility, is 0.48 against 0.24. That's one made-up series, not a rule. With other data the equity-heavy mix can easily earn more.

The drawdown row separates them most. A fell about 23% from its peak and B about 17%, and A took 73 months to climb back from its low against B's 48. An annual return figure never shows you years underwater.

*Open the Diversification tab.*

The correlation matrix shows equity and bonds moved somewhat opposite in this sample, at −0.32. The variance table shows that in A, the equity fund drives more than 100% of the portfolio's variance. The bond fund's share is slightly negative, so 70% of the money carried essentially all of the risk.

*Change A's equity to 60 and bonds to 35, press Enter.*

Every figure updates. The total has to equal 100%, and the tool won't calculate until it does.

*Open Stress testing.*

I built two shocks into the invented data: in three chosen months, equity loses an extra 11 percentage points and bonds an extra 2. The dates and sizes are illustrative. This is not what happened in 2008 or 2020, and it's not a forecast. In the first window A fell about 15% and B about 11%. The full-period drawdown was deeper, because the invented decline continued after the window closed, so a fixed window shows only one slice of a bad period. With real data loaded locally, these tables replay actual historical periods.

The main lesson for me was that a return number without volatility, drawdown and recovery next to it doesn't tell you much."

### Technical overview (30 seconds)

"All the calculations are in Python with pandas and NumPy, and the dashboards are built in Streamlit. The public version runs Python inside the browser with Stlite, so it's hosted for free on GitHub Pages, with no server and no paid services. There's an automated test suite that checks the calculations and the dashboards, and it runs on every change. The public demo only ever uses synthetic data. Locally, the market page can pull historical data from the Federal Reserve's FRED service."

### Closing (30 seconds)

"So that's the project. It's a descriptive tool. It doesn't forecast, it doesn't recommend anything, and the demo data is invented. What I got out of it was a much better feel for why advisors look past returns: volatility, drawdowns, recovery, and correlations that change over time. I'd really value your view on what a professional would expect to see that's missing here."

## Questions and answers

**1. Why did you build this?**
To learn how risk is measured in practice by building it myself, and to have something concrete to discuss. It's a learning project, not a product.

**2. How are the calculations done?**
In Python. Returns are monthly. Annualized return is the compound annual growth rate. Volatility is the sample standard deviation of monthly returns times √12. Drawdown compares each month-end value with its prior peak. The methodology documents in the repository give every formula.

**3. What does correlation tell you here, and what doesn't it?**
Pearson r measures how consistently two series moved in a straight-line relationship relative to their averages, from −1 to +1. It doesn't measure how large the moves were, it doesn't prove one caused the other, and it says nothing about the future.

**4. Is a positive stock-yield correlation good or bad for a balanced portfolio?**
Because bond prices fall when yields rise, a positive stock-yield correlation means stocks and bonds tended to move in opposite directions. That is generally the helpful case for diversification. A negative value means they tended to fall together, as many investors saw in 2022. On its own it doesn't tell you how big the offset was.

**5. Why do correlations change over time?**
The drivers change. When inflation is the main worry, rising yields can hurt stocks and bonds together. When growth is the worry, bonds tend to rally as stocks fall. The rolling chart shows that movement. The tool describes it but doesn't explain the cause.

**6. Why use rolling windows, and which length is right?**
There's no single right length. Short windows react quickly but are noisy. Long windows are stable but slow to show a change. Neighbouring windows share most of their months, so the line is smooth partly by construction.

**7. Are these results statistically significant?**
The tool doesn't test that. There are no p-values or confidence intervals. The labels weak, moderate and strong are descriptive cutoffs. With 24 observations, a fairly large r can appear by chance.

**8. Why price returns and not total returns on the market page?**
The free public index series excludes dividends, so the page says "price return" and discloses it. The Portfolio page expects total-return levels when you load your own data.

**9. What is the Sharpe ratio, and what are its limits?**
Average return above the risk-free rate per unit of volatility, annualized. It treats upside and downside swings the same. It assumes volatility is a full description of risk, and it depends on the period. It only makes sense to compare portfolios over the same dates and the same risk-free rate.

**10. Why is the risk-free rate set to zero?**
It's a neutral default so that nothing about the synthetic data looks like a real rate. You can enter any rate, and Sharpe updates. With a positive rate both Sharpe ratios fall.

**11. What does maximum drawdown miss?**
It's one number from one episode. It uses month-end values, so deeper falls within a month don't show. It doesn't say how often drawdowns happened. That's why recovery time and the drawdown chart sit next to it.

**12. How is recovery measured?**
From the lowest point until the portfolio regains its previous peak. It doesn't include the months spent falling. If the peak was never regained in the period, the tool says so instead of showing a number.

**13. How do you measure diversification?**
In three ways. Effective holdings is one over the sum of squared weights, so it only looks at weights. Share of variance shows how much of the portfolio's volatility each holding contributed. The correlation matrix shows how pairs of holdings moved. The second usually matters most. A 70/25/5 portfolio has 1.8 effective holdings by weight, but the equity fund drives essentially all the variance.

**14. How can a holding contribute negative variance?**
If it tends to move against the rest of the portfolio, adding it reduces total variance. The shares still add up to 100%.

**15. What assumptions does the portfolio model make?**
Monthly rebalancing to fixed weights, no fees, taxes, trading costs or cash flows, and returns measured at month end. Real portfolios drift between rebalances and pay costs, so results would differ.

**16. How do the stress tests work, and what are their limits?**
Each window compounds the portfolio's monthly returns over a fixed set of months and measures the deepest drawdown inside it. What the window contains depends on the data. With imported historical data it replays what actually happened in that period. In the public demo the data is invented, with deliberate shocks added: in 2008-09, 2008-10 and 2020-03, equity returns are lowered by 11 percentage points and bond returns by 2. Those results show how the calculation responds to a shock. They are not actual historical performance and not forecasts. Neither kind is a hypothetical scenario model. A window outside the selected period isn't shown as a partial result.

**17. Where does the data come from?**
The public demo generates synthetic data inside the browser. Locally, the market page can pull the S&P 500 and Treasury yields from FRED. The portfolio page accepts your own CSV of monthly total-return levels.

**18. Why synthetic data in the public version?**
So nothing public could be mistaken for real market evidence, and so I don't redistribute data I don't have the right to share. The trade-off is that the demo numbers mean nothing about real markets. They only show the method.

**19. How do you know the numbers are right?**
There are automated tests for the calculations, including hand-checked cases, and for the dashboards and the browser build. They run on every change. The formulas follow standard definitions and are written up in the methodology files. That said, it hasn't been independently audited.

**20. Couldn't a client misread this as advice?**
That's a real risk, so every page says it's descriptive research, the data is labelled as synthetic, and the tool never says which portfolio is better. It shows trade-offs and leaves the judgement to the person.

**21. What are the biggest limitations?**
Synthetic public data, monthly frequency, only two dashboards, no costs or taxes, no significance testing, FRED data without point-in-time history, and limited asset coverage. It's a research and learning tool, not a production system.

**22. How would you expand it?**
Total-return data for the market page, downside measures such as Sortino ratio, and rolling volatility. Also rebalancing drift and costs, and confidence intervals on correlations. Each would need its own testing and documentation before I'd show it.

**23. What did you learn?**
That the definitions matter: price versus total return, yields versus bond prices, peak-to-trough versus trough-to-recovery. Small wording choices can make a correct number misleading. And returns are only half the conversation.
