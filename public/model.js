'use strict';
const sum = a => a.reduce((s,x)=>s+x,0);
const mean = a => sum(a)/a.length;
const center = a => { const m=mean(a); return a.map(v=>v-m) };
const dot = (a,b) => sum(a.map((x,i)=>x*b[i]));
function corr(x,y){
  const a=center(x), b=center(y), norm=Math.sqrt(dot(a,a)*dot(b,b));
  return norm && a.length>=3 ? Math.max(-1, Math.min(1,dot(a,b)/norm)) : null;
}
function market(rows,year,window){
  const x=rows.map(r=>r[1]),y=rows.map(r=>r[year===10?2:3]);
  return {x,y, r:corr(x,y), rolling:rows.slice(window-1).map((_,i)=>
    corr(x.slice(i,i+window), y.slice(i,i+window)))};
}
function spread(r){return Math.round((r[5]-r[1])*100)}
function streak(values){
  let best=0,start=0,n=0;
  values.forEach((v,i)=>{
    n=v<0?n+1:0;
    if(n>best){best=n; start=i+1-n}
  });
  return {best,start,end:start+best-1};
}
function path(returns){
  const wealth=[1], dd=[0];
  let high=1, peak=0, trough=0, lastHigh=0;
  for(const r of returns){
    const w=wealth.at(-1)*(1+r);
    wealth.push(w);
    if(w>=high*(1-1e-12)){lastHigh=wealth.length-1;high=Math.max(high,w)}
    dd.push(Math.min(0,w/high-1));
    if(dd.at(-1)<dd[trough]){peak=lastHigh;trough=dd.length-1}
  }
  const recovery=wealth.findIndex((w,i)=>i>trough && w>=wealth[peak]*(1-1e-12));
  return {wealth,dd,depth:dd[trough],peak,trough,recovery,total:wealth.at(-1)-1};
}
function portfolio(rows,weights,rf){
  if(weights.some(v=>!Number.isFinite(v)||v<0)||Math.abs(sum(weights)-100)>1e-8)
    throw Error('Each portfolio needs nonnegative weights totaling 100%.');
  const w=weights.map(v=>v/100), returns=rows.map(r=>dot(w,r.slice(1)));
  const p=path(returns), a=center(returns), n=returns.length, varianceSum=dot(a,a);
  const sd=Math.sqrt(varianceSum/(n-1)), monthly=(1+rf/100)**(1/12)-1;
  const risk=w.map((v,i)=>v*dot(a,center(rows.map(r=>r[i+1])))/varianceSum);
  return {...p,returns,risk, annual:p.wealth.at(-1)**(12/n)-1,vol:sd*Math.sqrt(12),
    sharpe:sd>1e-14?(mean(returns)-monthly)*Math.sqrt(12)/sd:null};
}
if(typeof module!=='undefined') module.exports={market,spread,streak,portfolio,path};
