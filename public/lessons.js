'use strict';
function curriculum(){
  const june=rates.find(r=>r[0]==='2023-06-30'),aug=rates.find(r=>r[0]==='2024-08-30');
  const {r,rolling}=market(sample,10,24);
  const p=portfolio(assets,[70,25,5],0);
  const money=i=>'$'+(p.wealth[i]*100).toFixed(2);
  return [
    {name:'Read a yield curve',label:'Treasury study',source:'U.S. Treasury',steps:[
      {title:'Which yield is higher?',intro:'A spread compares two rates on the same date. Subtract the 2-year yield from the 10-year yield. One percentage point equals 100 basis points (bp).',
       date:'June 2023',values:[['2-year',june[1]+'%'],['10-year',june[5]+'%']],
       ask:'What was the 10-year minus 2-year spread?',choices:['+106 bp','−106 bp','−1.06 bp'],answer:1,
       hints:['Check the order. Start with the smaller 10-year yield.','','That difference is in percentage points. Multiply it by 100.'],
       why:`${june[5]}% − ${june[1]}% = −1.06 percentage points, or ${sign(spread(june))} bp. The shorter maturity yielded more. This pair was inverted.`},
      {title:'Does zero mean the whole curve is flat?',intro:'A single spread compares just two points. The full curve shows how rates vary across several borrowing periods.',
       date:'August 2024',values:[['2-year',aug[1]+'%'],['10-year',aug[5]+'%'],['30-year',aug[7].toFixed(2)+'%']],
       ask:'What can we say about this month-end?',choices:['All rates were equal','The 2-year yielded more than the 10-year','The 2-year and 10-year matched'],answer:2,
       hints:['Look at the 30-year rate.','Compare the two numbers at the left.',''],
       why:'The spread was zero, but the 30-year yield was higher. The gap between two maturities cannot describe every bend in the curve.'}
    ]},
    {name:'Interpret a correlation',label:'Market research',source:'Simulated data',steps:[
      {title:'Find the stronger relationship',intro:'Correlation measures how closely two variables follow a straight-line pattern. The sign tells you the direction. Distance from zero tells you the strength.',
       date:'Stock returns and 10-year yield changes',values:[['2014–15',coef(rolling[0])],['2023–24',coef(rolling.at(-1))]],
       ask:'Which two-year window had the stronger linear relationship?',choices:['2023–24','2014–15','They were equally strong'],answer:0,
       hints:['','A negative value indicates direction. Compare the magnitudes.','Compare the distances from zero, ignoring the signs.'],
       why:`${coef(rolling.at(-1))} is farther from zero than ${coef(rolling[0])}. Higher stock returns tended to coincide with higher yield changes in the later window.`},
      {title:'Change the time window',intro:'A rolling window recalculates correlation using a moving set of months. A full-period result combines all the months, including periods when the relationship differed.',
       date:'Through December 2024',values:[['132 months',coef(r)],['Last 24 months',coef(rolling.at(-1))]],
       ask:'What does the difference tell us?',choices:['Rising yields caused stock gains','The measured relationship depends on the dates','Stocks rose in 84% of months'],answer:1,
       hints:['A shared pattern cannot establish cause.','','Correlation measures association. It is not a frequency.'],
       why:'The simulation changes the relationship over time. The last 24 months are also part of the longer sample, so these are overlapping measurements.'}
    ]},
    {name:'Understand portfolio risk',label:'Portfolio risk',source:'Simulated data',steps:[
      {title:'Measure a loss from the peak',intro:'Drawdown measures the fall from a previous high. Divide the low balance by the peak balance and subtract one. The original deposit can be different from the peak.',
       date:'Portfolio A · 70% stocks, 25% bonds, 5% cash',values:[['Start','$100.00'],['Peak',money(p.peak)],['Low',money(p.trough)]],
       ask:'About how far did A fall from its peak?',choices:['14%','26%','23%'],answer:2,
       hints:['That compares the low with the initial $100.','The dollar loss is about $26. Divide by the peak balance.',''],
       why:`A fell ${pct(-p.depth)} using unrounded values. It took ${p.recovery-p.trough} months after the low to regain the previous peak.`},
      {title:'Why can a risk share exceed 100%?',intro:'A weight measures dollars invested. A risk share measures how much a holding contributes to the portfolio’s variation in returns. Two holdings can partly offset each other.',
       date:'Portfolio A · Share of variance',values:[['Stocks',pct(p.risk[0])],['Bonds and cash',pct(p.risk[1]+p.risk[2])]],
       ask:'Why is the stock risk share above 100%?',choices:['Other holdings softened the swings','More than 100% was invested in stocks','The portfolio lost all its money'],answer:0,
       hints:['','The stock weight was 70%. Look at the other contribution.','A risk contribution is different from a loss.'],
       why:'The signed contributions add to 100%. In this simulation, bonds and cash together offset some stock risk. A negative risk share alone tells us nothing about profit or loss.'}
    ]}
  ];
}
const lessonKey='fpi.lessons.v1';
let progress=[0,0,0];
try{
  const saved=JSON.parse(localStorage.getItem(lessonKey));
  if(Array.isArray(saved)&&saved.length===3&&saved.every(x=>[0,1,2].includes(x)))progress=saved;
}catch{}
function lessonPage(title,html){
  if(!$('modal').open)showModal(title,html);
  else{
    $('dialogTitle').textContent=title;
    $('body').innerHTML=html;
    $('modal').scrollTop=0;
  }
  $('dialogTitle').tabIndex=-1;
  $('dialogTitle').focus({preventScroll:true});
}
function lessons(){
  lessonPage('Mini lessons',`<p>Choose a topic. Each lesson has two short examples with feedback. Your settings stay as they are. Progress stays in this browser.</p>
    <div class="courses">${curriculum().map((c,i)=>`<button data-course="${i}"><span><small>${c.label}</small>${c.name}</span><span class="blue">${progress[i]===2?'Review ›':progress[i]+'/2 ›'}</span></button>`).join('')}</div>
    <div class="row"><small>${sum(progress)} of 6 questions complete</small><progress value="${sum(progress)}" max="6" aria-label="Questions completed"></progress></div>`);
  document.querySelectorAll('[data-course]').forEach((b,i)=>b.onclick=()=>lesson(i,progress[i]%2));
}
function comparison(q){
  const numbers=q.values.map(([,s])=>parseFloat(s.replace('$','').replace('−','-')));
  const extent=Math.max(...numbers.map(Math.abs)), signed=Math.min(...numbers)<0;
  return q.values.map(([label,value],k)=>{
    const n=numbers[k], length=Math.abs(n)/extent*(signed?50:100);
    const start=(signed?50:0)-(n<0?length:0);
    return `<div class="bar"><small>${label}</small><i aria-hidden="true" class="${signed?'signed':''}"><em style="width:${length}%;left:${start}%;background:${n<0?blue:gold}"></em></i><b>${value}</b></div>`;
  }).join('');
}
function lesson(i,j){
  const course=curriculum()[i],q=course.steps[j];
  lessonPage(course.name,`<div class="lesson"><div class="row"><small>${course.source}</small><small>Question ${j+1} of 2</small></div>
  <h3>${q.title}</h3><p>${q.intro}</p>
  <section class="sample"><small>${q.date}</small>${comparison(q)}</section>
  <h3>${q.ask}</h3><div class="answers">${q.choices.map((s,k)=>`<button data-answer="${k}">${s}</button>`).join('')}</div>
  <p role="status" id="hint"></p><div class="row"><button class="quiet" id="allLessons">All lessons</button><button hidden id="continue"></button></div></div>`);
  $('allLessons').onclick=lessons;
  const buttons=document.querySelectorAll('[data-answer]');
  buttons.forEach((b,k)=>b.onclick=()=>{
    const ok=k===q.answer;
    b.className=ok?'correct':'retry';
    $('hint').textContent=ok?'Correct. '+q.why:q.hints[k]+' Try again.';
    if(ok){
      buttons.forEach(btn=>btn.disabled=true);
      progress[i]=Math.max(progress[i],j+1);
      try{localStorage.setItem(lessonKey,JSON.stringify(progress))}catch{}
      const next=$('continue');
      next.hidden=false;
      next.textContent=j?'Finish lesson':'Next question';
      next.onclick=j?lessons:()=>lesson(i,1);
      next.focus({preventScroll:true});
    }
    $(ok?'continue':'hint').scrollIntoView({block:'nearest'});
  });
}
