'use strict';
// Keep explanations tied to the same observations, selections and precision as the plots.
function explanation(id, title, paragraphs){
  return `<details class="explain" id="guide-${id}"><summary>${title}</summary>`+
    paragraphs.map(p=>`<p>${p}</p>`).join('')+'</details>';
}
function treasuryGuide(rows,y){
  return {
    caption:'A yield is an annual rate. The spread shows how much more or less the 10-year Treasury yields than the 2-year. Below zero, the 2-year yields more. That’s an inversion.',
    sideCaption:'Each dot shows the annual yield for one maturity on the selected date. Moving right means more years until repayment.',
    reading(i){
      const two=rows[i][1].toFixed(2),ten=rows[i][5].toFixed(2),gap=Math.abs(y[i]);
      const result=gap===0?'The two yields were equal.':
        `The 10-year yield was ${gap} basis point${gap===1?'':'s'} ${y[i]<0?'below':'above'} the 2-year yield.`;
      return `<strong>${date(rows[i][0])}</strong> · ${result} ${ten}% − ${two}% = ${sign(y[i]/100,2)} percentage points.`;
    },
    method:explanation('yields','How to read the two charts',[
      '<b>Follow the amber line through time.</b> Each point compares two borrowing periods on the last published day of a month. A yield is an annual rate. A basis point (bp) is 0.01 percentage point. Multiply the difference between the quoted rates by 100 to get the spread in bp.',
      '<b>Read the blue curve across maturities.</b> It holds the date fixed and shows seven yields from 2 to 30 years. The amber chart keeps just the gap between two of those dots. A zero spread means those two rates match, even if the rest of the curve bends.',
      '<b>Why the distinction matters.</b> A wider spread could reflect a rise in the 10-year rate, a fall in the 2-year rate or both. Move the slider one month and compare the two rates to see what changed.',
      '<b>Measurement limits.</b> The U.S. Treasury estimates par yields at fixed maturities from market quotes. These are the coupon rates that would price bonds at face value. Treasury changed its curve-fitting method in December 2021. Month-end observations can miss reversals during the month. An inversion alone cannot tell us whether or when a recession will occur. <a href="https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/treasury-yield-curve-methodology/" target="_blank" rel="noopener">Treasury methodology ↗</a>'
    ])
  };
}
function describeR(value){
  const r=Number(value.toFixed(2)),mag=Math.abs(r);
  if(mag<0.10)return 'There is little straight-line association. A curved pattern could still exist.';
  const strength=mag<0.30?'weak':mag<0.50?'moderate':'strong';
  return `This is a ${strength} ${r>0?'positive':'negative'} correlation. Above-average stock returns tended to pair with ${r>0?'above':'below'}-average yield changes.`;
}
function marketGuide(rows,x,y,rolling,year,w){
  return {
    caption:`Each point compares stock returns and ${year}-year yield changes over ${w} months ending on that date. Near +1 they moved together. Near −1 they moved in opposite directions.`,
    sideCaption:'Each dot is one month. Read stock returns across and yield changes up the chart. A rise of 0.01 percentage point is one basis point (bp).',
    reading(i){
      return `<strong>${date(rows[i][0])} – ${date(rows[i+w-1][0])}</strong> · r = ${coef(rolling[i])}. ${describeR(rolling[i])}`;
    },
    example(i){
      const j=i+w-1;
      return `<p>The blue dot for ${date(rows[j][0])} pairs a stock return of ${sign(x[j],2)}% with a yield change of ${sign(y[j],1)} bp.</p>`;
    },
    method:explanation('correlation','What correlation measures and what it misses',[
      `<b>Compare the two lines.</b> The dashed line uses all ${rows.length} months in your date range. The amber line recalculates the relationship one month at a time. Each new point keeps ${w-1} months from the prior window, drops the oldest observation and adds the newest. Overlapping points share most of their data.`,
      '<b>Read the dots.</b> An upward slope suggests a positive relationship. A downward slope suggests a negative one. A coefficient near zero indicates little straight-line association. A single unusual month can have a large effect, especially in a short window.',
      '<b>Calculate Pearson’s r.</b> Subtract each series’ mean from its monthly values. Sum the paired products of these deviations and divide by the square root of the product of the two sums of squared deviations. The result has no units. A correlation of +0.80 does not imply an 80% chance of a gain.',
      '<b>Interpret carefully.</b> The model pairs monthly stock price returns with changes in yield. A move from 4.00% to 4.10% is +10 bp. Bond prices generally fall as yields rise, all else equal. These figures cannot establish causation or measure the total return on a bond.',
      '<b>Reading the labels.</b> On the displayed absolute value of r, the labels start at 0.10 for weak, 0.30 for moderate and 0.50 for strong. These are descriptive conventions. They say nothing about statistical significance or predictive accuracy. <a href="https://online.stat.psu.edu/stat200/Lesson12" target="_blank" rel="noopener">Penn State’s correlation primer ↗</a>'
    ])
  };
}
function portfolioGuide(pair,dates,growth){
  const money=v=>'$'+(100*v).toFixed(2);
  return {
    caption:growth?'Both portfolios start with $100. The lines track how each balance changes as gains and losses compound. The higher line is worth more at that month-end.':
      'Each line shows how far a portfolio has fallen from its own highest value so far. Zero means it is at a high. A deeper dip means a larger loss from that peak.',
    sideCaption:'Weights show how each $100 is divided among stocks, bonds and cash at the start of each month.',
    reading(i){
      const [a,b]=pair;
      let result;
      if(growth){
        const diff=Math.round(a.wealth[i]*10000)-Math.round(b.wealth[i]*10000);
        result=diff===0?'Both portfolios have the same balance to the nearest cent.':
          `Portfolio ${diff>0?'A':'B'} was $${(Math.abs(diff)/100).toFixed(2)} ahead. Compare drawdowns to see the losses along the way.`;
      }else{
        const peak=a.wealth[i]/(1+a.dd[i]);
        result=`Portfolio A was worth ${money(a.wealth[i])} against its high of ${money(peak)}. `+
          (Math.abs(a.dd[i])<0.00005?'Its drawdown rounds to zero.':`It was ${pct(-a.dd[i])} below that high.`);
      }
      return `<strong>${date(dates[i])}</strong> · ${result}`;
    },
    method:explanation('paths','How growth and drawdowns fit together',[
      '<b>Growth compounds.</b> A 10% gain takes $100 to $110. A 10% loss then leaves $99 because the loss applies to the larger balance. Each simulated monthly return is the sum of each asset’s return multiplied by its target weight.',
      '<b>Drawdown resets at a new high.</b> Divide the current balance by its highest balance so far and subtract one. A fall from $120 to $90 is a 25% drawdown, even if the account started at $100. It takes a 33.3% gain from $90 to recover.',
      '<b>Compare the same dates.</b> The totals above the chart show ending balances in Growth or the deepest losses in Drawdown. The slider shows one month. The two portfolios may reach their worst losses at different times.',
      '<b>Assumptions.</b> The model reinvests distributions and restores target weights monthly. It excludes deposits, withdrawals, fees, taxes and trading costs. Month-end measurements can miss deeper losses within a month.'
    ])
  };
}
function performanceGuide(pair,dates,rf){
  const p=pair[0],trough=date(dates[p.trough]);
  const example=p.depth===0?'Portfolio A never fell below its previous high.':
    `Portfolio A fell ${pct(-p.depth)} from its ${date(dates[p.peak])} high to its ${trough} low. `+
    (p.recovery<0?'It had yet to regain that high at the end of the sample.':`It regained the high in ${date(dates[p.recovery])}, ${p.recovery-p.trough} months after the low.`);
  return `<p>${example}</p>`+explanation('metrics','How to compare the five measures',[
    '<b>Annual growth</b> is the steady yearly rate that would turn the starting balance into the ending balance. Divide ending wealth by starting wealth, raise it to 12 divided by the number of months, then subtract one.',
    '<b>Volatility</b> measures how widely returns vary. It counts upside and downside moves. To annualize volatility, the model multiplies the sample standard deviation of monthly returns by √12. This scaling assumes monthly returns are uncorrelated and have stable variance.',
    `<b>Sharpe ratio</b> measures excess return per unit of volatility. The model converts your ${rf}% annual risk-free rate to its compounded monthly equivalent, subtracts it from the average monthly return, divides by monthly volatility and multiplies by √12. The ratio is undefined at zero volatility. Compare portfolios using the same period and benchmark rate.`,
    '<b>Maximum drawdown</b> is the deepest fall from a previous month-end high. <b>Trough to recovery</b> counts months from the low until the balance regains that high. It excludes the time spent falling.'
  ]);
}
function contributionGuide(p,weights){
  const k=p.risk.indexOf(Math.max(...p.risk));
  const label=['stocks','bonds','cash'][k];
  const offset=p.risk.some(x=>x<0);
  return `<p>In Portfolio A, ${label} had a ${Number(weights[k].toFixed(4))}% target weight and contributed ${pct(p.risk[k])} of the variation in returns. ${p.risk[k]>1.00005?'That share exceeds 100% because the other holdings together offset some of the swings.':offset?'Negative contributions show where a holding offset some of the swings.':'An asset’s weight and its contribution to risk can differ.'}</p>`+
    explanation('shares','Why a risk share can be negative',[
      '<b>Weight measures dollars.</b> A risk share measures how much a holding contributed to portfolio variance, a measure of how widely returns vary around their average. A holding that tends to offset the rest of the portfolio can have a negative share even with a positive weight.',
      '<b>Calculation.</b> Multiply each asset’s weight by the covariance of its returns with the portfolio’s returns, then divide by portfolio variance. Covariance measures how two series vary together. The signed shares sum to 100% before rounding. A negative share does not tell you whether the asset earned a profit.'
    ]);
}
function stressGuide(stress,from,to){
  const p=stress[0];
  return `<p>${from===to?'In '+from:'From '+from+' through '+to}, $100 in Portfolio A ended at $${(100*(1+p.total)).toFixed(2)}. Its largest drop from a high within that period was ${pct(Math.abs(p.depth))}.</p>`+
    explanation('stress','How to read a stress test',[
      '<b>Total return</b> compares the balance just before the first selected month with the final balance. <b>Worst drawdown</b> tracks the deepest decline from a high reached since that starting point. A portfolio can recover before the end of the period and still have experienced a large loss.',
      'Choose a preset or change the dates to compare the same months for both portfolios. The chart above still covers the full sample. Only this table resets its starting point.',
      'The simulation subtracts 11 percentage points from stock returns and 2 from bond returns in September and October 2008 and March 2020. The dates identify simulated shocks. The returns are invented.'
    ]);
}
