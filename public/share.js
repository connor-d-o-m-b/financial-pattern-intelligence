/* Self-contained chart export. Uses only the active view's observations. */
function chartCard(v,i,caption,progress=1){
  const font='Segoe UI, Arial, sans-serif', gold='#ffb54b', blue='#73cbd7', muted='#adb8c7';
  const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
  const label=(x,y,s,size=28,fill=muted,weight=400,anchor='start')=>
    `<text x="${x}" y="${y}" font-size="${size}" fill="${fill}" font-weight="${weight}" text-anchor="${anchor}">${esc(s)}</text>`;
  const rule=(x,y,b,c,color,d='none')=>`<path d="M${x},${y} L${b},${c}" stroke="${color}" stroke-width="2" stroke-dasharray="${d}"/>`;
  const real=v.unit==='bp',risk=!!v.y2;
  const values=v.y.concat(v.y2||[]);
  const fmt=k=>v.fmt(k);
  const lo=real?-160:risk?(v.unit==='$'?Math.floor(Math.min(...values)/10)*10:Math.floor(Math.min(...values)*20)/20):-1;
  const hi=real?200:risk?(v.unit==='$'?Math.ceil(Math.max(...values)/10)*10:0):1;
  const x=k=>158+942*k/(v.y.length-1),y=t=>445+405*(hi-t)/(hi-lo);
  const end=v.dates.at(-1),date=d=>'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ')[+d.slice(5,7)-1]+' '+d.slice(0,4);
  const title=real?'10-year minus 2-year Treasury yield':risk?v.chart:'Equity returns & '+v.year+'-year yield changes';
  const sub=real?'U.S. Treasury   /   Month-end observations':risk?'Simulated portfolios   /   Monthly rebalancing':'Simulated data   /   '+v.window+'-month rolling correlation';
  let s=`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1200" viewBox="0 0 1200 1200" font-family="${font}">
  <defs><linearGradient id="fade" x1="0%" y1="0%" x2="0%" y2="100%"><stop stop-color="${gold}" stop-opacity=".3"/><stop offset="1" stop-color="${gold}" stop-opacity=".015"/></linearGradient></defs>
  <rect width="1200" height="1200" fill="#0c0e11"/>
  <path transform="translate(66 50) scale(1.45)" fill="${gold}" d="M1 27V16L9 12V27ZM12 27V10L20 6V27ZM23 27V5L31 1V27Z"/>`;
  s+=label(130,87,'Financial Pattern Intelligence',31,'#f4f6fa',600)+label(1130,87,'By Connor',27,muted,400,'end')+rule(68,123,1132,123,'#32383f');
  s+=label(68,202,title,49,'white',600)+label(70,258,sub,29,real?blue:gold);
  s+=label(68,370,fmt(v.y[i]),76,gold,600)+label(1125,365,date(v.dates[i]),49,'white',500,'end');
  if(risk)s+=label(460,370,fmt(v.y2[i]),64,blue,600);
  if(real)s+=`<rect x="158" y="${y(0)}" width="942" height="${850-y(0)}" fill="#302019"/>`;
  for(let k=0;k<=4;k++){
    const t=real?[-160,-80,0,80,160][k]:lo+(hi-lo)*k/4;
    const tick=real?Math.round(t):risk?(v.unit==='$'?'$'+Math.round(t):Math.round(100*t)+'%'):t.toFixed(1);
    s+=rule(158,y(t),1100,y(t),t?'#33373e':'#8a95a4',t?'6 7':'none')+label(136,y(t)+9,tick,25,muted,400,'end');
  }
  const steps=Math.min(4,v.dates.length-1);
  for(let j=0;j<=steps;j++){
    const k=Math.round((v.dates.length-1)*j/steps);
    s+=label(x(k),901,date(v.dates[k]),24,muted,400,'middle');
  }
  function trace(a,col,dash=false){
    const path=a.map((t,k)=>x(k)+','+y(t)).join(' L');
    return (dash?'':`<path d="M${path} V850 H158 Z" fill="url(#fade)"/>`)+
      `<path d="M${path}" stroke="${col}" fill="none" stroke-width="5" stroke-linejoin="round" stroke-dasharray="${dash?'11 6':'none'}"/>`;
  }
  s+=trace(v.y,gold);
  if(v.y2)s+=trace(v.y2,blue,true);
  if(v.base!=null)s+=rule(158,y(v.base),1100,y(v.base),blue,'11 6');
  s+=rule(x(i),420,x(i),850,'#abb3bf','7 7');
  for(const [a,c] of [[v.y,gold],[v.y2,blue]])if(a)s+=`<circle cx="${x(i)}" cy="${y(a[i])}" r="19" fill="${c}" opacity=".23"/><circle cx="${x(i)}" cy="${y(a[i])}" r="10" stroke="#101215" stroke-width="4" fill="${c}"/>`;
  const amount=v.y[i],captionLines=caption||(real?
    [amount===0?'The 2-year and 10-year yields were equal.':`The 10-year yield was ${Math.abs(amount)} basis point${Math.abs(amount)===1?'':'s'} ${amount<0?'below':'above'}`,
    amount===0?'':`the 2-year yield in ${date(v.dates[i])}.`]:
    risk?['Portfolio A is solid amber. Portfolio B is dashed blue.',v.unit==='$'?'Each portfolio starts at $100.':'Each loss is measured from the previous high.']:
    [`The dashed line shows the full-period correlation of ${fmt(v.base)}.`,'Each point on the amber line uses a rolling window.']);
  s+=rule(68,949,1132,949,'#32383f')+`<g opacity="${progress}">`+label(68,1016,captionLines[0],35,'white',600)+label(68,1066,captionLines[1],35,'white',600)+'</g>';
  s+=label(68,1146,real?'Source · U.S. Treasury daily par yield curve rates':'Source · Financial Pattern Intelligence simulation',24)+label(1130,1146,'Educational research',24,muted,400,'end');
  return s+'</svg>';
}
if(typeof module!=='undefined') module.exports=chartCard;
