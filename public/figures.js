const $=s=>document.querySelector(s),tau=2*Math.PI,{cos:C,sin:S}=Math;
const menu=$('.menu');if(menu)menu.onclick=()=>menu.setAttribute('aria-expanded',$('nav').classList.toggle('open'));
function init(canvas){
 const g=canvas.getContext('2d'),hero=canvas.id==='hero',kind=canvas.dataset.shape
 let w,h,d,seed,rot=-.27;
 function rnd(){seed=seed*16807%2147483647;return seed/2147483647}
 function resize(){d=Math.min(2,window.devicePixelRatio||1);w=canvas.clientWidth;h=canvas.clientHeight;if(!w||!h)return;canvas.width=w*d;canvas.height=h*d;g.setTransform(d,0,0,d,0,0);paint()}
 function paint(){
 if(!w||!h)return
 seed=133;g.clearRect(0,0,w,h)
 const mark=(x,y,r)=>g.fillRect(x,y,r,r);
 if(hero||kind==='spiral'){
   // A widening spiral. Each turn meets the same direction at a new radius.
   g.save()
   if(!hero){g.fillStyle='#0d2252';g.fillRect(0,0,w,h)}
   const size=hero?Math.min(w*.445,h*.48):Math.min(w,h)*.6
   g.translate(w*(hero ? .51 : .5),h*(hero ? .46 : .5))
   g.fillStyle=hero?'#2252b840':'#b0caff55'
   for(let i=0;i<2800;i++){
     const a=rnd()*tau,r=size*(.35+rnd()*.87)
     mark(r*C(a),r*S(a),rnd()*1.55)
   }
   g.rotate(rot)
   const turns=3.24*tau
   for(let j=0;j<94;j++){
     const offset=j/93-.5
     g.strokeStyle=hero?(j%9?'#2555e94d':'#102e89a8'):(j%9?'#90caff70':'#effcffd9')
     g.lineWidth=j%9 ? .68 : 1.08
     g.beginPath()
     for(let i=0;i<=640;i++){
       const t=i/640, a=t*turns, envelope=Math.sin(t*Math.PI)**.45
       const r=size*(.046+.91*t+offset*envelope*(.15+.09*C(a*2.5+offset*2)))
       const ang=a+.53*offset*S(a*1.5)*envelope
       const x=r*C(ang),y=r*S(ang)
       g.lineTo(x,y)
       if(j%9===0&&i%8===0)mark(x,y,1.45)
     }
     g.stroke()
   }
   for(let n=1;n<=3;n++){
     const r=size*(.046+.91*n*tau/turns)
     g.beginPath();g.arc(r,0,3.2+n*.65,0,tau)
     g.fillStyle=hero?'#102d81':'#ffda98';g.fill()
     g.lineWidth=1.6;g.strokeStyle=hero?'white':'#102d81';g.stroke()
   }
   g.restore()
   return
 }
 let colors={absence:['#0c1c47','#bed9ff'],memory:['#172654','#8bd3ff'],scent:['#082e39','#72f1d8'],checks:['#14295a','#85caff'],signal:['#ffe9cf','#af4c20'],inner:['#e0e2fb','#693b9e'],mind:['#d8e8ff','#173dbb'],agent:['#131e42','#96c4ff'],space:['#f7e6d8','#ba5024'],time:['#dee3ff','#5043b6'],belief:['#d4ece8','#00796d'],cosmos:['#e5e6ef','#20365e'],water:['#cbeef8','#1369af'],life:['#eeead2','#747026'],loop:['#efdded','#942d72']}
 let [bg,fg]=colors[kind]||colors.mind;g.fillStyle=bg;g.fillRect(0,0,w,h);g.fillStyle=fg;g.strokeStyle=fg
 const scale=Math.max(w*.46,h*.8)
 g.save();g.translate(w*.53,h*.54);g.rotate(-.24);g.globalAlpha=.72
 if(kind==='absence'){
   // The unmarked centre takes its shape from the points surrounding it.
   const radius=Math.min(w,h)*.29
   for(let i=0;i<18000;i++){
    const a=tau*rnd(), r=radius*(1+2.4*Math.pow(rnd(),3)), dot=.35+1.55*rnd()
    g.globalAlpha=(.3+.6*rnd())*(.66+.34*C(a-.4))
    mark(r*C(a),r*S(a),dot)
   }
   g.globalAlpha=.5
   for(let i=0;i<7;i++){g.beginPath();g.arc(0,0,radius*(1+i*.08),-.3+i*.35,1.8+i*.58);g.stroke()}
 }else if(kind==='memory'){
 // Three braided traces for the three AR-14 experiments.
 for(let j=0;j<3;j++){
  const a=tau*j/3;
  g.strokeStyle=['#94dcff','#79ead4','#ffca86'][j];
  g.fillStyle=g.strokeStyle;
  for(let n=0;n<44;n++){
   const v=n/43-.5;
   g.beginPath();
   for(let i=0;i<=360;i++){
    const t=i/360,x=(t-.5)*scale*3.3;
    const y=scale*(.32*S(t*11+a+v)+.14*v*C(t*18-a)+.055*S(t*24+v));
    g.lineTo(x,y);
    if(rnd()<.015){g.globalAlpha=.78;mark(x,y+(rnd()-.5)*33,1.35)}
   }
   g.lineWidth=.72;g.globalAlpha=.35;g.stroke()
  }
 }
 }else if(kind==='scent'){
 // Fine overlapping plumes diverge from a single filament.
 for(let j=0;j<126;j++){
  const v=j/125
  g.beginPath()
  for(let i=0;i<=280;i++){
   const t=i/280,x=scale*(2.9*t-1.52)
   const y=scale*(.16*S(10*t+v*2)+t*(.62*S(14*t+v*5)+.31*C(6*t-8*v)))
   g.lineTo(x,y)
   if(rnd()<.065){g.globalAlpha=rnd()*.72;mark(x+(rnd()-.5)*32,y+(rnd()-.5)*60,1.3)}
  }
  g.globalAlpha=.31;g.lineWidth=.8;g.strokeStyle=j%6?'#72f1d8':'#ffe39f';g.stroke()
 }
 }else if(kind==='checks'){
 for(let i=-12;i<=12;i++){
  const y=i*18;
  g.beginPath();
  for(let x=-w;x<=w;x+=3)g.lineTo(x,y+42*S(x/64+i*.17));
  g.globalAlpha=.38;g.stroke();
  for(let j=-11;j<=11;j++){
   const x=j*30,dy=y+42*S(x/64+i*.17);
   g.fillStyle=rnd()>.87?'#ffb890':'#96dcff';g.globalAlpha=rnd()*.9+.1;
   g.beginPath();g.arc(x,dy,1+rnd()*3.1,0,tau);g.fill()
  }
 }
 }else if(kind==='signal'){
 for(let i=0;i<8000;i++){
  const x=(rnd()*2-1)*w,y=(rnd()*2-1)*h;
  g.globalAlpha=rnd()*.4;mark(x,y,1.1)
 }
 for(let i=0;i<62;i++){
  g.beginPath();const p=(i-31)/31;
  for(let x=-w;x<=w;x+=2){
    let depth=scale*.41/(1+Math.pow(Math.abs((x+scale*.05)/(.35*scale)),6));
    g.lineTo(x,(p*.42-.23)*scale+depth*(1+.5*p)+S(x/17+p*10)*3)
  }
  g.globalAlpha=.25+.42*rnd();g.lineWidth=.8;g.stroke()
 }
 }else if(kind==='inner'){
 for(let j=1;j<=120;j++){
  g.beginPath();const r=scale*j/110;
  for(let i=0;i<=240;i++){let a=tau*i/240,rr=r*(1+.22*S(a*4+j*.035));g.lineTo(rr*C(a),rr*S(a)*.62)}
  g.globalAlpha=.48;g.lineWidth=.86;g.stroke()
 }
 }else if(kind==='agent'||kind==='belief'){
 for(let i=-14;i<15;i++)for(let j=-10;j<11;j++){
  let a=(i-j)*18,b=(i+j)*9;g.globalAlpha=.16;g.strokeRect(a,b,18,9)
  if(rnd()<.32){g.globalAlpha=rnd()*.9+.1;let t=10+rnd()*36;g.fillRect(a,b-t,1,t);g.fillRect(a-2,b-t-2,5,5)}
 }
 }else if(kind==='space'||kind==='cosmos'){
 for(let i=0;i<19000;i++){let a=rnd()*tau,r=scale*.87*Math.pow(rnd(),.58),x=r*C(a),y=r*S(a);g.globalAlpha=rnd()*.62;mark(x,y,1.5)}
 g.lineWidth=.7;for(let i=0;i<42;i++){g.beginPath();g.ellipse(0,0,scale*(.42+i*.03),scale*(.09+i*.004),i*.008,0,tau);g.stroke()}
 }else if(kind==='mind'||kind==='loop'){
 let r=scale*.68;for(let j=0;j<136;j++){let v=j*tau/136;g.beginPath();for(let i=0;i<=200;i++){let u=i*tau/200,rr=r*(.84+.23*C(v)+.105*S(5*u+2*v));g.lineTo(rr*C(u),rr*S(u)*.85+.2*r*S(v+2*u))}g.lineWidth=.6;g.stroke()}
 }else{for(let j=0;j<70;j++){g.beginPath();for(let x=-w;x<w;x+=2)g.lineTo(x,(j-35)*4+S(x/42+j/12)*40*C(j/19)+S(x/22)*8);g.lineWidth=.8;g.stroke()}}
 g.restore()
 }
 new ResizeObserver(resize).observe(canvas);resize()
 if(hero){
 let down=false,start,last,run=!matchMedia('(prefers-reduced-motion: reduce)').matches,btn=$('#motion');
 function tick(t){if(!run)return;if(!down&&!document.hidden&&(!last||t-last>65)&&canvas.getBoundingClientRect().bottom>0){rot+=.004;paint();last=t}requestAnimationFrame(tick)}
 function sync(){btn.textContent=run?'Ⅱ':'▶';btn.setAttribute('aria-label',run?'Pause figure':'Rotate figure');if(run)requestAnimationFrame(tick)}
 btn.onclick=()=>{run=!run;sync()};sync()
 canvas.onpointerdown=e=>{down=true;start=e.clientX;canvas.setPointerCapture(e.pointerId)}
 canvas.onpointermove=e=>{if(down){rot+=(e.clientX-start)*.009;start=e.clientX;paint()}}
 canvas.onpointerup=canvas.onpointercancel=()=>down=false
 canvas.onkeydown=e=>{if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();rot+=e.key==='ArrowLeft'?-.1:.1;paint()}}
 }
}
document.querySelectorAll('canvas').forEach(init)

const query = $('#query');
if (query) {
 const tabs = [...document.querySelectorAll('[data-topic]')];
 const tiles = [...document.querySelectorAll('.tile')];
 function filter() {
   const category = tabs.find(b=>b.getAttribute('aria-pressed')==='true').dataset.topic;
   const terms = query.value.trim().toLowerCase().split(/\s+/);
   let count = 0;
   for (const tile of tiles) {
     tile.hidden = !(category==='All'||tile.dataset.cat===category) ||
       !terms.every(term=>tile.textContent.toLowerCase().includes(term));
     if(!tile.hidden) count++;
   }
   $('#count').textContent = count+' publication'+(count===1?'':'s');
   $('#empty').hidden = count>0;
 }
 tabs.forEach(b=>b.onclick=()=>{
   tabs.forEach(t=>t.setAttribute('aria-pressed',t===b));
   filter();
 });
 query.addEventListener('input',filter);
 $('#empty button').onclick=()=>{query.value='';tabs[0].click();query.focus()};
 filter();
}
if ($('#copycite')) $('#copycite').onclick=async()=>{
 const citation=$('.citation');
 try{
  await navigator.clipboard.writeText(citation.textContent);
  $('#copymsg').textContent='Citation copied.';
 }catch(e){
  const range=document.createRange();
  range.selectNodeContents(citation);
  const selection=window.getSelection();
  selection.removeAllRanges();
  selection.addRange(range);
  $('#copymsg').textContent='Text selected. Use your device’s Copy command.';
 }
};
function closeNav(){ $('nav').classList.remove('open');menu.setAttribute('aria-expanded','false') }
$('nav').addEventListener('click', closeNav);
window.addEventListener('resize',()=>{
 if (menu.getAttribute('aria-expanded')==='true' && !menu.getClientRects().length) closeNav();
});
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&$('nav').classList.contains('open')){closeNav();menu.focus()}
});

// The ordered list stays readable in print and when scripts are disabled.
const hotel = $('.hotel');
if (hotel) {
 const stages = [...hotel.querySelectorAll('.stages > li')];
 const back = hotel.querySelector('.previous'), next = hotel.querySelector('.advance');
 let step = 0;
 function showStep(i) {
   step = i;
   hotel.dataset.step = String(i + 1);
   stages.forEach((el, n) => el.classList.toggle('active', n === i));
   hotel.querySelector('.progress').textContent = 'Step ' + (i+1) + ' of ' + stages.length;
   back.disabled = i === 0;
   next.textContent = i === stages.length - 1 ? 'Restart ↺' : 'Next →';
 }
 back.onclick = () => showStep(Math.max(0, step - 1));
 next.onclick = () => showStep((step + 1) % stages.length);
 showStep(0);
 hotel.querySelector('.hotel-screen').hidden = false;
}

const share = $('#share');
if (share) {
  const link = $('link[rel="canonical"]').href;
  const message = share.querySelector('[role="status"]');
  const button = share.querySelector('button');
  share.hidden = false;
  if (!navigator.share) button.textContent = 'Copy essay link';
  button.onclick = async () => {
    message.textContent = '';
    if (navigator.share) {
      try {
        await navigator.share({title: $('h1').textContent, url: link});
        return;
      } catch (err) {
        if (err.name === 'AbortError') return;
      }
    }
    try {
      await navigator.clipboard.writeText(link);
      message.textContent = 'Essay link copied.';
    } catch {
      message.textContent = link;
    }
  };
}

const archiveQuery = $('#archive-query');
if (archiveQuery) {
 const panel = $('.archive-search');
 const entries = [...document.querySelectorAll('.archive .entry')];
 const status = $('#archive-count');
 fetch('/full-text.json').then(response=>response.json()).then(({records})=>{
  const byUrl = new Map(records.map(r=>[r.url,r]));
  const rows = entries.map(el=>{
   const url = new URL(el.querySelector('h2 a').getAttribute('href'),'https://research.appearinity.com/');
   const r = byUrl.get(url.href);
   const passage = r.text.replace(/\s+/g,' ');
   return {el, passage, index:(el.textContent+' '+passage).toLowerCase().replace(/\s+/g,' ')};
  });
  function findText(){
   const term = archiveQuery.value.trim().toLowerCase().replace(/\s+/g,' ');
   let hits=0;
   for(const {el,index,passage} of rows){
    el.hidden=!index.includes(term);
    if(el.hidden) continue;
    hits++;
    const snippet = el.querySelector('.excerpt');
    const pos = term ? passage.toLowerCase().indexOf(term) : -1;
    snippet.hidden = pos<0;
    if(pos<0) continue;
    const start=Math.max(0,pos-70), end=Math.min(passage.length,pos+term.length+95);
    const mark=document.createElement('mark');
    mark.textContent=passage.slice(pos,pos+term.length);
    snippet.replaceChildren((start?'…':'')+passage.slice(start,pos),mark,passage.slice(pos+term.length,end)+(end<passage.length?'…':''));
   }
   status.textContent=hits ? hits+' of '+rows.length+' entries' : 'No matches. Try a shorter phrase or clear the search.';
  }
  archiveQuery.addEventListener('input',findText);
  findText();
  panel.hidden=false;
 }).catch(()=>{
  panel.textContent='Search unavailable. Open the text edition above and use Find to search every article.';
  panel.hidden=false;
 });
}
