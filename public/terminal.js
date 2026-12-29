'use strict';
const $=id=>document.getElementById(id);
const {rates,market:sample,assets}=JSON.parse($('data').textContent);
const source='https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve';
const tenure=[2,3,5,7,10,20,30];
const gold='#ffb54b', blue='#73cbd7', grid='#303640';
const months='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ');
const date=s=>months[+s.slice(5,7)-1]+' '+s.slice(0,4);
const pct=x=>(100*x).toFixed(2)+'%';
const sign=(x,n=0)=>(+x.toFixed(n)>0?'+':'')+x.toFixed(n).replace('-','−').replace(/^−0\.00$/,'0.00');
const coef=x=>sign(x,2);
const stat=(label,value,c='')=>`<div class="stat"><small>${label}</small><b class="${c}">${value}</b></div>`;
const line=(label,v)=>`<div class="line"><span>${label}</span><b>${v}</b></div>`;
const icon=d=>`<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
const knobs=icon('M3 7h4m4 0h10M3 17h10m4 0h4M7 5h4v4H7zM13 15h4v4h-4z');
const exp=`<button class="export" id="save" aria-label="Export analysis">${icon('M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5')}<span>Export</span></button>`;
const story=(title,copy)=>`<section class="panel story">${icon('M2 17l7-7 4 4 9-10m-7 0h7v7')}<div><h2>${title}</h2><p>${copy}</p></div></section>`;
const table=(heads,rows)=>`<table><thead><tr>${heads.map(x=>'<th>'+x+'</th>').join('')}</tr></thead><tbody>${rows.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')}</tbody></table>`;
const options=(arr,i,fmt=x=>x)=>arr.map((x,j)=>`<option value="${j}" ${i===j?'selected':''}>${fmt(x)}</option>`).join('');
const seg=(arr,sel)=>`<div class="seg">${arr.map(x=>`<button data-choice="${x}" aria-pressed="${sel===x}">${x}</button>`).join('')}</div>`;
const form=(label,content)=>`<label class="control">${label}${content}</label>`;
const state={treasury:{span:'All',i:53},market:{year:10,w:24,start:0,end:131,i:108},
  risk:{weights:[[70,25,5],[40,50,10]],rf:0,mode:'Growth',i:216,from:20,to:26}};
let tab,view,pos;
function showModal(title,content){
  pauseChart();
  $('dialogTitle').textContent=title;
  $('body').innerHTML=content;
  $('modal').showModal();
  $('modal').scrollTop=0;
}
$('close').onclick=()=>$('modal').close();
$('guide').onclick=()=>showModal('Methods & project',`
<p>I built Financial Pattern Intelligence to understand how the time period and the assets you choose can change the way you interpret risk. <strong>— Connor</strong></p>
<h3>Treasury study</h3><p>I took the last published par yields in each calendar month from January 2019 through December 2025. The spread is the 10-year yield minus the 2-year yield in basis points. One percentage point equals 100 basis points. A negative spread means this pair is inverted. Month-end readings can miss changes between dates.</p>
<p><a href="${source}" target="_blank" rel="noopener">U.S. Treasury daily par yield curve rates ↗</a> · Fixed historical sample. Treasury changed its curve interpolation method in December 2021.</p>
<h3>Market research</h3><p>The Python generator varies the relationship between invented stock returns and yield changes over time. Pearson’s r measures linear association, from −1 to +1. Each point uses the indicated number of consecutive monthly pairs. Adjacent windows overlap. Shorter samples can produce more extreme values. Yield changes differ from bond returns.</p>
<h3>Portfolio risk</h3><p>Two hypothetical portfolios rebalance monthly. Returns include reinvestment and exclude taxes, fees and trading costs. Annual growth compounds monthly returns. Volatility uses sample standard deviation times √12. Sharpe uses mean monthly excess return divided by monthly standard deviation, scaled by √12.</p>
<p>Drawdown measures loss from the previous high. Each risk share equals the asset weight times its covariance with portfolio returns, divided by portfolio variance. A negative share indicates an offset to risk in this sample.</p>
<p>Both simulations use the original Python model’s generated observations. Results are descriptive and cannot predict returns. No personal data leaves your device when you change settings.</p>
<h3>Behind the project</h3><p>Built with AI assistance using Python, NumPy, pandas and JavaScript. <a href="https://github.com/connor-d-o-m-b/financial-pattern-intelligence" target="_blank" rel="noopener">Explore the Python model ↗</a></p>`);
if(location.protocol==='file:')$('classic').hidden=true;
function download(file,content,type){
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([content],{type}));a.download='FPI-'+tab+file;
  document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
}
function share(){
  showModal('Export analysis',`<p>${view.title} · ${view.tag}</p><p>Save the selected settings and findings, or download the underlying monthly observations for this view.</p><br><div class="actions"><button class="export" id="card">Chart (.svg)</button><button id="report">Research note (.txt)</button><button id="csv">Monthly data (.csv)</button></div>`);
  $('card').onclick=()=>download('.svg',chartCard(view,pos),'image/svg+xml;charset=utf-8');
  $('csv').onclick=()=>download('.csv',view.csv.map(row=>row.join(',')).join('\r\n'),'text/csv;charset=utf-8');
  $('report').onclick=()=>download('.txt',['Financial Pattern Intelligence — Connor',view.title,view.tag,view.note,
    'Selected month-end: '+view.dates[pos],view.readout(pos),$('caption').textContent,$('reading').textContent,view.guide.sideCaption,
    ...Array.from($('main').querySelectorAll('.chartPanel details p,.both details p'),el=>el.textContent),
    ...Array.from(document.querySelectorAll('#findings h2, #findings p, #findings table'),el=>el.tagName==='TABLE'?el.innerText:el.textContent),
    'For education only. These results describe the sample and do not predict future returns.'].join('\n\n'),'text/plain;charset=utf-8');
}
function treasuryView(s){
  const rows=rates.slice(-({'1Y':12,'3Y':36,'5Y':60,All:84})[s.span]);
  const y=rows.map(spread),dates=rows.map(r=>r[0]),low=Math.min(...y),high=Math.max(...y);
  const {start,end,best}=streak(y),count=y.filter(x=>x<0).length;
  const selected=rows[s.i]??rows.at(-1);
  const range=best?date(dates[start])+' through '+date(dates[end]):'';
  const guide=treasuryGuide(rows,y);
  return {guide,title:'U.S. Treasury yield curve',tag:'Historical data',dates,y,unit:'bp',fmt:v=>sign(v)+' bp',
    chart:'10Y − 2Y spread',control:seg(['1Y','3Y','5Y','All'],s.span),
    choose:x=>{s.span=x; const offset={All:0,'5Y':24,'3Y':48,'1Y':72}[x];
      s.i=Math.max(0,rates.indexOf(selected)-offset);if(rates.indexOf(selected)<offset)s.i=83-offset},
    stats:stat('Period high',sign(high)+' bp')+stat('Period low',sign(low)+' bp')+stat('Inverted',count+' / '+rows.length,'gold'),
    key:'Spread in basis points',region:count?'Below zero':'',side:'Yield curve',ticks:6,
    detail:i=>`<div class="figure gold">${sign(y[i])} <small>bp</small></div><p>${y[i]===0?'Flat at 2 and 10 years':y[i]<0?'Inverted':'Upward from 2 to 10 years'} · ${dates[i]}</p>
      <p class="caption">${guide.sideCaption}</p><div class="mini" id="mini"></div><div class="tail">${line('2-year yield',rows[i][1].toFixed(2)+'%')}${line('10-year yield',rows[i][5].toFixed(2)+'%')}${line('30-year yield',rows[i][7].toFixed(2)+'%')}</div>`,
    mini:i=>smallPlot(tenure,rows[i].slice(1),false),
    extra:story(best?`The 10-year yield closed below the 2-year at ${best} consecutive month-ends.`:'The 10-year yield never finished a month below the 2-year in this sample.',
      (best?`From ${range}, the spread was negative at each month-end. `:'')+
      `The lowest reading was ${sign(low)} basis points in ${date(dates[y.indexOf(low)])}. A negative spread means the shorter maturity yielded more. This comparison covers month-ends only. <a href="${source}" target="_blank" rel="noopener">Source · U.S. Treasury ↗</a>`)+
      `<section class="panel more"><div class="panelhead"><h2>Year-end observations</h2><small>Par yields by maturity</small></div><p class="intro">Each row compares the last published yields in December. These snapshots can hide changes during the year. Use the monthly chart to see what happened in between.</p>`+
      table(['Date','2-year','10-year','Spread'],rows.filter(r=>r[0].slice(5,7)==='12').reverse().map(r=>[r[0],r[1].toFixed(2)+'%',r[5].toFixed(2)+'%',sign(spread(r))+' bp']))+'</section>',
    readout:i=>[date(dates[0])+' to '+date(dates.at(-1)), '10Y minus 2Y = '+sign(y[i])+' bp',...tenure.map((k,j)=>k+'Y '+rows[i][j+1].toFixed(2)+'%')].join('\n'),
    note:'Last available par yields each month. 10Y minus 2Y, in basis points. Source: '+source,
    csv:[['date',...tenure.map(t=>t+'Y_pct'),'spread_bp'],...rows.map(r=>[...r,spread(r)])]};
}
function marketView(s){
  const rows=sample.slice(s.start,s.end+1),{x,y,r,rolling}=market(rows,s.year,s.w);
  const dates=rows.slice(s.w-1).map(r=>r[0]);
  const latest=rolling.at(-1);
  const guide=marketGuide(rows,x,y,rolling,s.year,s.w);
  return {guide,axes:{x,y},year:s.year,window:s.w,title:'Equities & Treasury yields',tag:'Simulated data',dates,y:rolling,base:r,fmt:coef,
    period:date(rows[0][0])+' – '+date(rows.at(-1)[0]),unit:'r',chart:'Rolling correlation',
    actions:`<select aria-label="Treasury maturity" id="year"><option value="10">10-year yield</option><option value="2" ${s.year===2?'selected':''}>2-year yield</option></select><button id="adjust">${knobs} Dates</button>`,
    control:seg([6,12,24,36,60].filter(v=>v<rows.length).map(v=>v+'M'),s.w+'M'),
    choose:v=>{s.w=parseInt(v);s.i=rows.length-s.w},
    stats:stat('Full period',coef(r))+stat('Latest '+s.w+'M',coef(latest),'gold')+stat('Months',rows.length),
    key:s.w+'-month r',second:'Full period',side:'Window detail',
    detail:i=>`<div class="figure gold">${coef(rolling[i])}</div><p>${date(rows[i][0])} – ${date(dates[i])}</p>
    <p class="caption">${guide.sideCaption}</p><div class="mini" id="mini"></div><div class="tail">${line('Equity return · monthly mean',mean(x.slice(i,i+s.w)).toFixed(2)+'%')}${line('Yield change · monthly mean',sign(mean(y.slice(i,i+s.w)),1)+' bp')}${guide.example(i)}</div>`,
    mini:i=>smallPlot(x.slice(i,i+s.w),y.slice(i,i+s.w),true),
    extra:story('How much does the time window matter?',`The correlation between simulated equity returns and changes in the ${s.year}-year yield was ${coef(r)} across ${rows.length} months and ${coef(latest)} in the last ${s.w}. The simulation deliberately changes this relationship over time. Short windows are sensitive to individual observations. These coefficients describe linear association and cannot establish causation.`),
    readout:i=>'Window '+rows[i][0]+' to '+dates[i]+' | r = '+coef(rolling[i]),
    note:`Synthetic equity price returns (%) and ${s.year}-year yield changes (bp). ${rows[0][0]} to ${rows.at(-1)[0]}. Pearson correlation. Overlapping ${s.w}-month windows.`,
    csv:[['month','equity_return_pct','yield_'+s.year+'y_change_bp','r_'+s.w+'m'],...rows.map((row,i)=>[row[0],x[i],y[i],rolling[i-s.w+1]??''])]};
}
const names=['Equities','Bonds','Cash'];
function riskView(s){
  const pair=s.weights.map(w=>portfolio(assets,w,s.rf));
  const growth=s.mode==='Growth', series=pair.map(p=>growth?p.wealth.map(v=>v*100):p.dd);
  const dates=['2006-12',...assets.map(r=>r[0])],fmt=growth?v=>'$'+v.toFixed(2):pct;
  const comp=(label,f)=>[label,...pair.map(f)];
  const vLabel=i=>(growth?'Wealth':'Drawdown')+' | A '+fmt(series[0][i])+' | B '+fmt(series[1][i])+' | Annual risk-free rate '+s.rf+'%';
  const stress=pair.map(p=>path(p.returns.slice(s.from,s.to+1)));
  const recovery=p=>p.depth===0?'No loss':p.recovery<0?'Unrecovered':(p.recovery-p.trough)+' mo';
  const menu=id=>`<select id="${id}" aria-label="Stress ${id}">${options(assets,s[id],r=>date(r[0]))}</select>`;
  const guide=portfolioGuide(pair,dates,growth);
  return {guide,title:'Portfolio risk',tag:'Simulated data',dates,y:series[0],y2:series[1],unit:growth?'$':'%',fmt,
    actions:`<button id="adjust">${knobs} Edit allocations</button>`,
    chart:growth?'Growth of $100':'Drawdown history',control:seg(['Growth','Drawdown'],s.mode),choose:v=>s.mode=v,
    stats:stat(growth?'Portfolio A':'Worst A',fmt(growth?series[0].at(-1):pair[0].depth),'gold')+
      stat(growth?'Portfolio B':'Worst B',fmt(growth?series[1].at(-1):pair[1].depth),'blue')+stat('Horizon','18 yrs'),
    side:'Monthly snapshot',key:'Portfolio A',second:'Portfolio B',
    detail:i=>`<div class="stats">${series.map((v,j)=>stat(j?'Portfolio B':'Portfolio A',fmt(v[i]),j?'blue':'gold')).join('')}</div>
      <p>${growth?'Account values':'Drawdowns'} at ${date(dates[i])}</p><br><h3>Target weights</h3><p class="caption">${guide.sideCaption}</p>`+
      table(['Asset','A','B'],names.map((n,k)=>[n,...s.weights.map(w=>w[k]+'%')]))+
      '<p>Portfolios reset to these weights at each month-end. Both use the same 216 simulated monthly returns.</p>',
    extra:`<div class="grid more"><section class="panel"><div class="panelhead"><h2>Performance & risk</h2><small>Annual risk-free rate · ${s.rf}%</small></div><p class="intro">Compare the pace of growth with the size of the swings and the time it took each portfolio to recover.</p>`+
      table(['Metric','A','B'],[comp('Annual growth',p=>pct(p.annual)),comp('Volatility',p=>pct(p.vol)),comp('Sharpe ratio',p=>p.sharpe?.toFixed(2)??'—'),comp('Max drawdown',p=>pct(p.depth)),comp('Trough to recovery',recovery)])+
      performanceGuide(pair,dates,s.rf)+'</section><section class="panel"><div class="panelhead"><h2>Risk contributions</h2></div><p class="intro">Which holdings drove the ups and downs? Compare these percentages with the target weights above.</p>'+
      table(['Asset','A','B'],names.map((n,i)=>comp(n,p=>pct(p.risk[i]))))+
      contributionGuide(pair[0],s.weights[0])+'</section></div>'+
      `<section class="panel more"><div class="panelhead"><h2>Stress test</h2><div class="actions"><button id="one">Shock 1</button><button id="two">Shock 2</button>${menu('from')} – ${menu('to')}</div></div><p class="intro">Compare how the same two portfolios fared over a shorter period. Both preset shocks use invented returns, even though the dates are real.</p>`+
      table(['Within period','A','B'],[['Total return',...stress.map(p=>pct(p.total))],['Worst drawdown',...stress.map(p=>pct(p.depth))]])+
      stressGuide(stress,date(assets[s.from][0]),date(assets[s.to][0]))+'</section>',
    readout:i=>vLabel(i),
    note:`Hypothetical monthly rebalancing. Equities / bonds / cash (%): A ${s.weights[0].join('/')}, B ${s.weights[1].join('/')}. Stress period ${assets[s.from][0]} to ${assets[s.to][0]}.`,
    csv:[['month','equity','bonds','cash','return_A','return_B','wealth_A','wealth_B','drawdown_A','drawdown_B'],...assets.map((r,i)=>[...r,...pair.map(p=>p.returns[i]),...pair.map(p=>100*p.wealth[i+1]),...pair.map(p=>p.dd[i+1])])]};
}
function settings(){
  const s=state[tab],risk=tab==='risk';
  const content=risk?`<p>Enter percentage weights for each portfolio. Each column must total 100%.</p>
    <div class="fields"><span>Asset</span><b class="gold">A (%)</b><b class="blue">B (%)</b>
    ${names.map((n,k)=>'<span>'+n+'</span>'+s.weights.map((w,j)=>`<input type="number" min="0" max="100" step="any" required id="w${j}${k}" value="${w[k]}" aria-label="${n} ${j?'B':'A'}">`).join('')).join('')}<span>Total</span><output id="a"></output><output id="b"></output></div>
    ${form('Annual risk-free rate (%)',`<input aria-label="Risk-free rate" id="rf" type="number" required min="-99" max="100" step="any" value="${s.rf}">`)}`:
    ['start','end'].map(k=>form(k==='start'?'First month':'Last month',`<select id="${k}">${options(sample,s[k],r=>date(r[0]))}</select>`)).join('');
  showModal(risk?'Edit allocations':'Analysis period',`<form id="settings">${content}<p role="alert" class="error" id="error"></p><br><div class="actions"><button class="export">Apply changes</button><button id="reset" type="button">Reset defaults</button></div></form>`);
  const read=()=>s.weights.map((w,j)=>w.map((_,k)=>+$('w'+j+k).value));
  if(risk){
    $('settings').oninput=()=>read().forEach((w,j)=>$(j?'b':'a').value=+sum(w).toFixed(6)+'%');
    $('settings').oninput();
  }
  const done=()=>{$('modal').close();render();$('adjust').focus()};
  $('reset').onclick=()=>{Object.assign(s,risk?{weights:[[70,25,5],[40,50,10]],rf:0}:{start:0,end:131,w:24,i:108});done()};
  $('settings').onsubmit=e=>{
    e.preventDefault();
    if(risk){
      const weights=read();
      if(weights.some(w=>Math.abs(sum(w)-100)>1e-8))return $('error').textContent='Each portfolio must total 100%.';
      Object.assign(s,{weights,rf:+$('rf').value});
    }else{
      const start=+$('start').value,end=+$('end').value;
      if(end-start+1<s.w+1)return $('error').textContent='Choose at least '+(s.w+1)+' months for multiple rolling observations.';
      Object.assign(s,{start,end,i:end-start+1-s.w});
    }
    done();
  };
}
const svg=(w,h,body,label)=>`<svg class="plot" role="img" aria-label="${label}" viewBox="0 0 ${w} ${h}">${body}</svg>`;
const rule=(x,y,x2,y2,c=grid,dash='')=>`<path d="M${x},${y}L${x2},${y2}" stroke="${c}" stroke-dasharray="${dash||'none'}" fill="none"/>`;
const txt=(x,y,t,a='middle',c='')=>`<text x="${x}" y="${y}" text-anchor="${a}" ${c?'fill="'+c+'"':''}>${t}</text>`;
const dotAt=(x,y,r,c)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`;
function smallPlot(xs,ys,scatter){
  const el=$('mini'),w=el.clientWidth,h=el.clientHeight;
  const fixed=timer!==null;
  const rangeX=fixed&&scatter?view.axes.x:xs,rangeY=fixed&&scatter?view.axes.y:ys;
  const ymin=fixed&&!scatter?0:Math.min(...rangeY),ymax=fixed&&!scatter?6:Math.max(...rangeY);
  const xmin=Math.min(...rangeX),xmax=Math.max(...rangeX);
  const X=x=>48+(x-xmin)/(xmax-xmin)*(w-65);
  const Y=y=>16+(ymax-y)/(ymax-ymin)*(h-46);
  let out='';
  for(const t of [0,.5,1]){
    const v=ymin+t*(ymax-ymin);
    out+=rule(44,Y(v),w-9,Y(v))+txt(38,Y(v)+4,scatter?Math.round(v):v.toFixed(2)+'%','end');
  }
  if(scatter){
    if(xmin<0&&xmax>0)out+=rule(X(0),9,X(0),h-26,'#626977','3 3');
    if(ymin<0&&ymax>0)out+=rule(44,Y(0),w-10,Y(0),'#626977','3 3');
    for(const x of [xmin,(xmin+xmax)/2,xmax])out+=txt(X(x),h-6,x.toFixed(1)+'%');
  }else{
    out+='<polyline fill="none" stroke="'+blue+'" stroke-width="2" points="'+xs.map((x,i)=>X(x)+','+Y(ys[i])).join(' ')+'"/>';
    xs.forEach(x=>{if([2,5,10,20,30].includes(x)&&(w>315||x!==5))out+=txt(X(x),h-6,x+'Y')});
  }
  xs.forEach((x,i)=>out+=`<g><title>${scatter?x.toFixed(2)+'%, '+ys[i].toFixed(1)+' bp':x+'Y · '+ys[i].toFixed(2)+'%'}</title>${dotAt(X(x),Y(ys[i]),scatter&&i===xs.length-1?5:4,scatter&&i!==xs.length-1?gold:blue)}</g>`);
  el.innerHTML=svg(w,h,out,scatter?'Stock returns and yield changes. The blue dot marks the selected month.':xs.map((x,i)=>x+' years '+ys[i]+'%').join(', '));
}
let pixel,timer=null;
function playLabel(){
  const b=$('play'),on=timer!==null;
  b.innerHTML=icon(on?'M8 5v14M16 5v14':'M6 4l13 8-13 8Z')+'<span>'+(on?'Pause':'Play')+'</span>';
  b.setAttribute('aria-label',on?'Pause chart':'Play chart');
  b.title=on?'Pause month-by-month playback':'Play month by month';
}
function pauseChart(){
  if(timer===null)return;
  clearInterval(timer);timer=null;
  playLabel();
  view.mini?.(pos);
}
function playChart(){
  if(timer!==null)return pauseChart();
  $('main').classList.remove('reveal');
  const last=view.y.length-1;
  timer=setInterval(()=>{
    inspect(pos+1);
    if(pos===last)pauseChart();
  },Math.max(180,Math.min(550,26000/last)));
  playLabel();
  inspect(pos===last?0:pos);
}
function moveTo(i){
  pauseChart();
  $('main').classList.remove('reveal');
  inspect(i);
}
function draw(){
  const v=view,el=$('plot'),w=el.clientWidth,h=el.clientHeight;
  const left=tab==='risk'?53:42,right=w-12,bottom=h-30,top=14;
  const n=v.y.length,X=i=>left+i/(n-1)*(right-left);
  const all=v.y.concat(v.y2||[]);
  const lo=Math.min(...all,tab==='risk'&&v.unit==='$'?100:0),hi=Math.max(...all,0);
  const raw=(hi-lo)/4,scale=10**Math.floor(Math.log10(raw||1));
  const step=[1,1.5,2,2.5,3,4,5,6,8,10].find(k=>k*scale>=raw)*scale;
  const min=tab==='market'?-1:Math.floor(lo/step)*step,max=tab==='market'?1:Math.ceil(hi/step)*step;
  const Y=v=>top+(bottom-top)*(max-v)/(max-min);
  pixel={X,Y,left,right};
  let out=`<defs><linearGradient id="fill" x2="0" y2="1"><stop stop-color="${gold}" stop-opacity=".26"/><stop offset="1" stop-color="${gold}" stop-opacity=".008"/></linearGradient></defs>`;
  if(v.region)out+=`<rect x="${left}" y="${Y(0)}" width="${right-left}" height="${bottom-Y(0)}" fill="#44281e" opacity=".36"/>`;
  const ticks=tab==='market'?4:Math.round((max-min)/step);
  for(let i=0;i<=ticks;i++){
    const k=min+(max-min)*i/ticks,y=Y(k);
    const label=tab==='market'?k.toFixed(1):v.unit==='%'?Math.round(100*k)+'%':v.unit==='$'?'$'+Math.round(k):sign(k);
    out+=rule(left,y,right,y,Math.abs(k)<1e-8?'#747b86':grid,i===0||!k?'':'3 4')+txt(left-9,y+4,label,'end');
  }
  const years=v.dates.map((d,i)=>d.endsWith('-01')||d.slice(5,7)==='01'?i:-1).filter(i=>i>=0);
  const marks=years.length>2?years.filter((_,i)=>i%Math.ceil(years.length/Math.max(2,Math.floor((w-45)/68)))===0):
    [...new Set([0,Math.floor(n/2),n-1])];
  for(const i of marks){
    const d=v.dates[i];
    out+=rule(X(i),top,X(i),bottom,'#ffffff0c')+txt(X(i),h-6,years.length>2?d.slice(0,4):date(d).replace(' 20',' ’'),X(i)>w-31?'end':i===0?'start':'middle');
  }
  const trace=(a,c,dash=false)=>{
    const line=a.map((k,i)=>X(i).toFixed(2)+','+Y(k).toFixed(2)).join(' L');
    return (dash?'':`<path d="M${line} V${bottom} H${left} Z" fill="url(#fill)"/>`)+
      `<path d="M${line}" stroke="${c}" stroke-width="${dash?2:2.6}" stroke-dasharray="${dash?'6 4':'none'}" stroke-linejoin="round" fill="none"/>`+dotAt(right,Y(a.at(-1)),3,c);
  };
  out+='<g class="trace">'+trace(v.y,gold);
  if(v.y2)out+=trace(v.y2,blue,true);
  if(v.base!=null)out+=rule(left,Y(v.base),right,Y(v.base),blue,'6 4');
  el.innerHTML=svg(w,h,out+'</g><g id="marker"></g>',v.chart+' by month. Use the month slider to inspect values.');
  inspect(pos);
}
function inspect(i){
  const {X,Y}=pixel,v=view;
  pos=state[tab].i=Math.max(0,Math.min(i,v.y.length-1));
  const x=X(pos),y=Y(v.y[pos]);
  let marker=rule(x,5,x,$('plot').clientHeight-26,'#c5cbd6','4 4')+dotAt(x,y,10,'#ffb54b33')+dotAt(x,y,6,'#14171c')+dotAt(x,y,4,gold);
  if(v.y2)marker+=dotAt(x,Y(v.y2[pos]),4,blue);
  const display=v.fmt(v.y[pos])+(v.y2?' / '+v.fmt(v.y2[pos]):'');
  const width=display.length*7.35+20;
  const bx=Math.max(0,Math.min(x-width/2,$('plot').clientWidth-width));
  const by=y<54||y>100&&y+45<$('plot').clientHeight-28?y+14:y-40;
  $('marker').innerHTML=marker+`<rect x="${bx}" y="${by}" width="${width}" height="26" rx="5" fill="${gold}"/>`+txt(bx+width/2,by+17,display,'middle','#16130e');
  $('scrub').value=pos;
  $('scrub').setAttribute('aria-valuetext',date(v.dates[pos])+', '+display);
  $('when').value=$('date').textContent=date(v.dates[pos]);
  $('prev').disabled=pos===0;$('next').disabled=pos===v.y.length-1;
  $('reading').innerHTML=v.guide.reading(pos);
  $('detail').innerHTML=v.detail(pos);
  v.mini?.(pos);
}
function render(animate=true){
  pauseChart();
  $('main').classList.remove('reveal');
  const expanded=[...document.querySelectorAll('details.explain[open]')].map(el=>el.id);
  tab=location.hash.slice(1);
  if(!Object.hasOwn(state,tab))tab='treasury';
  document.querySelectorAll('nav a').forEach(a=>{
    if(a.hash==='#'+tab)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')
  });
  const s=state[tab];
  const v=view=({treasury:treasuryView,market:marketView,risk:riskView})[tab](s);
  pos=Math.min(v.y.length-1,s.i);
  $('main').innerHTML=`<div class="heading"><div><h1>${v.title}</h1><div class="tags"><span class="badge ${tab==='treasury'?'':'sim'}">${v.tag}</span> · ${v.period||date(v.dates[0])+' – '+date(v.dates.at(-1))}</div></div><div class="actions ${v.actions?'':'only'}">${v.actions||''}${exp}</div></div>
    <div class="grid"><section class="panel chartPanel">
    <div class="panelhead"><h2>${v.chart}</h2>${v.control}</div><p class="caption" id="caption">${v.guide.caption}</p><div class="stats">${v.stats}</div>
    <div class="key"><i></i>${v.key}${v.second?'<i class="dash"></i>'+v.second:''}${v.region?'<i class="region"></i>'+v.region:''}<button id="play" aria-label="Play chart"></button></div>
    <div id="plot" aria-describedby="caption reading"></div>
    <div class="scrub"><button id="prev" aria-label="Previous month">${icon('M15 5l-7 7 7 7')}</button><output for="scrub" id="when"></output><input id="scrub" type="range" aria-label="Inspect month" aria-describedby="reading" min="0" max="${v.y.length-1}" value="${pos}"><button id="next" aria-label="Next month">${icon('M9 5l7 7-7 7')}</button></div>
    <p class="interpretation" id="reading"></p>${tab==='treasury'?'':v.guide.method}</section>
    <aside class="panel side"><div class="row"><h2>${v.side}</h2><small id="date"></small></div><div id="detail"></div></aside></div>
    ${tab==='treasury'?'<div class="both">'+v.guide.method+'</div>':''}
    <div id="findings">${v.extra}</div>`;
  for(const id of expanded)if($(id))$(id).open=true;
  $('save').onclick=share;
  playLabel();$('play').onclick=playChart;
  $('prev').onclick=()=>moveTo(pos-1);$('next').onclick=()=>moveTo(pos+1);
  $('scrub').oninput=e=>moveTo(+e.target.value);
  const point=e=>{
    const {left,right}=pixel;
    moveTo(Math.round((e.clientX-$('plot').getBoundingClientRect().left-left)/(right-left)*(view.y.length-1)));
  };
  $('plot').onpointerdown=point;
  $('plot').onpointermove=e=>{if(e.buttons===1)point(e)};
  document.querySelectorAll('[data-choice]').forEach(b=>b.onclick=()=>{
    v.choose(b.dataset.choice);render();document.querySelector('[aria-pressed=true]').focus({preventScroll:true});
  });
  if($('adjust'))$('adjust').onclick=settings;
  if($('year'))$('year').onchange=e=>{s.year=+e.target.value;render();$('year').focus()};
  if(tab==='risk'){
    function stress(a,b,id){s.from=a;s.to=b;render(false);$(id).focus({preventScroll:true})}
    $('one').onclick=()=>stress(20,26,'one');$('two').onclick=()=>stress(157,160,'two');
    $('from').onchange=e=>stress(+e.target.value,Math.max(s.to,+e.target.value),'from');
    $('to').onchange=e=>stress(Math.min(s.from,+e.target.value),+e.target.value,'to');
  }
  draw();
  if(animate&&!window.matchMedia('(prefers-reduced-motion: reduce)').matches)$('main').classList.add('reveal');
}
window.addEventListener('hashchange',()=>{render();window.scrollTo(0,0)});
window.addEventListener('resize',()=>requestAnimationFrame(()=>{$('main').classList.remove('reveal');draw()}));
$('lessons').onclick=lessons;
document.addEventListener('visibilitychange',()=>{if(document.hidden)pauseChart()});
document.addEventListener('pointerdown',e=>{if(!e.target.closest('#play'))pauseChart()},true);
document.addEventListener('keydown',e=>{if(!e.target.closest('#play')||e.key==='Escape')pauseChart()},true);
$('main').addEventListener('animationend',e=>{if(e.animationName==='focusPoint'&&e.target.id==='marker')$('main').classList.remove('reveal')});
render();
