(() => {
'use strict';
const workerUrl=document.currentScript.dataset.worker;
const initial=JSON.parse(document.getElementById('pilot-data').textContent);
const repeat=JSON.parse(document.getElementById('repeat-data').textContent);

let result=initial,phase=0,view=0;
const el=id=>document.getElementById(id), fmt=n=>n.toFixed(2)+'%', points=n=>n.toFixed(2)+' pp', rate=k=>result.rates[k];
const data=[
 [
 ['Recall','retained','Memories kept','New experiences',AR14.checkpoints,1000,['positive','negative','neutral','intense','mild','personal','remote'],'Share of the original episodes still in a 512-slot cache. Select a group to compare models.'],
 ['Attention','interrupt','Task interruptions','New experiences',AR14.checkpoints,1000,['intense','mild','personal','remote','neutral','positive','negative'],'Chance that a cue interrupts the current task. A missing memory cannot interrupt.'],
 ['Task cost','task','Deadline test','New experiences',[1000],1000,['completed','correct','interrupted'],'A task takes ten ticks. Reading a possible correction costs two more. Correct means both correct and on time.']
 ],
 [
 ['Avoidance','approach','Approach a location','Safe observations',AR14.delays,0,['harm','safe','neutral','unexpected'],'Past outcomes differ. All four locations have the same payoff now. Higher means more approaches.'],
 ['Tags alone','tag_only','Approach with equal payoffs','Neutral observations',AR14.delays,0,['positive','negative'],'The reward stays fixed. Only the sign of a vivid, personally relevant association changes.'],
 ['Partner','partner','Choose a partner','Extra cost',[0,2,5,10,20],5,['help','plain'],'The candidate and alternative have identical past payoffs. Only the help tag and current cost change.'],
 ['Trust','trust','Rely on the adviser','Report step',Array.from({length:27},(_,i)=>i-6),0,['recovering','mirror'],'The adviser gives six wrong reports, followed by twenty correct ones. Zero marks the end of the errors. Negative steps are before that point. Mirror reverses the sequence.']
 ],
 [
 ['Reward conflict','conflict','Choose the second option','Points forgone',AR14.gaps,20,['favorable','reverse'],'The first option pays 100. The second pays 100 minus the selected gap. Favorable gives the second option a positive history and the first a negative one. Reverse swaps them.'],
 ['Context','context','Approach an unfamiliar option','Neutral steps',AR14.lags,0,['positive','negative','mixed'],'Previous context predicted outcomes in linked training. Independent training broke the link. Reset clears state. All test choices have equal value.']
 ]
];
function button(text,yes,fn){const b=document.createElement('button');b.textContent=text;b.setAttribute('aria-pressed',yes);b.onclick=fn;return b}
function metrics(){
 const r=result.rates;
 const items=[
 ['Retention',fmt(r['retained/F/positive/1000']),'Positive memories kept after 1,000 new episodes. Reward only kept '+fmt(r['retained/C/positive/1000'])+'.'],
 ['Equal payoffs',fmt(r['tag_only/F/positive/0'])+' vs '+fmt(r['tag_only/F/negative/0']),'Approach with a positive vs. negative tag. Both inputs have the same reward.'],
 ['Reward conflict',fmt(r['conflict/F/favorable/20']),'Chose 80 points over 100 with a favorable history. Reward only chose 80 in '+fmt(r['conflict/C/favorable/20'])+' of trials.']
 ];
 el('measures').innerHTML=items.map(([k,n,s])=>'<div class="snapshot"><small>'+k+'</small><b>'+n+'</b><p>'+s+'</p></div>').join('');
 el('decision-count').textContent=Object.values(result.counts).reduce((a,b)=>a+b).toLocaleString('en-US')+' decisions · Seed '+result.seed;
}
function select(p,v=0){
 phase=p;view=v;
 el('tabs').replaceChildren(...['14A · Memory & attention','14B · Preference & trust','14C · Conflict & context'].map((n,i)=>button(n,i===p,()=>{
   select(i);el('tabs').children[i].focus({preventScroll:true});
   if(location.protocol!=='file:') history.replaceState(null,'','#phase-'+['a','b','c'][i]);
   else location.hash='phase-'+['a','b','c'][i];
 })));
 el('pick').replaceChildren(...data[p].map((a,i)=>button(a[0],i===v,()=>{select(p,i);el('pick').children[i].focus({preventScroll:true})})));
 const [,metric,title,unit,levels,start,groups,description]=data[p][v];
 el('title').textContent=title;el('description').textContent=description;el('unit').textContent=unit;
 el('level').replaceChildren(...levels.map(n=>new Option(n,n)));el('level').value=start;el('level').disabled=levels.length===1;
 el('groups').replaceChildren(...groups.map(k=>new Option(k[0].toUpperCase()+k.slice(1),k)));
 draw();
}
function draw(){
 const metric=data[phase][view][1],label=el('groups').value,t=el('level').value;
 const ctx=metric==='context',names=ctx?AR14.context:AR14.models;
 const read=m=>rate([metric,m,label,t].join('/'));
 el('plot').innerHTML=names.map(m=>'<div class="line"><span>'+(ctx?m:m+' · '+AR14.names[m])+'</span><div class="track"><i class="'+m+'" style="width:'+read(m)+'%"></i></div><b>'+fmt(read(m))+'</b></div>').join('');
 const a=ctx?'Linked':'F',b=ctx?'Independent':'C';
 const extra=metric==='task'?' Average time spent on interruptions per task in F was '+(rate('task/F/interrupted/1000')*.02).toFixed(3)+' ticks.':'';
 el('takeaway').textContent=a+' minus '+b+' = '+points(read(a)-read(b))+' (percentage points).'+extra;
 const notes={retention:'Positive retention · F minus C',neutralCost:'Neutral recall · F minus C',personal:'Relevant minus distant · F',priority:'Intense minus mild · F',taskDone:'On time · F minus C',taskCorrect:'Correct and on time · F minus C',tag:'Positive minus negative · F',shuffled:'Positive minus negative · G',partner:'Help minus plain · F',conflict:'Favorable option · F minus C',linked:'Positive minus negative · Linked',independent:'Positive minus negative · Independent',decayed:'Positive minus negative · Linked'};
 const rows=Object.entries(result.contrasts).filter(([k,o])=>[o.left,o.right].some(path=>{const [x,m,g,y]=path.split('/');return x===metric&&y===t&&g===label}));
 el('pair').textContent=rows.map(([k,o])=>notes[k]+' = '+points(o.pp)+' · 95% interval '+o.lo.toFixed(2)+' to '+points(o.hi)).join(' • ');
}
const groups=document.createElement('select');groups.id='groups';groups.setAttribute('aria-label','Signal group');
el('level').after(groups);groups.onchange=el('level').onchange=draw;
function ready(message){for(const e of el('form').elements)e.disabled=false;el('advance').hidden=true;el('stop').hidden=true;el('stop').onclick=null;el('status').textContent=message;metrics();draw()}
function showSaved(run) {
 result=run;
 el('seed').value=run.seed;
 ready('Showing saved results for seed '+run.seed+'. Press Run all phases to recompute them.');
}
el('restore').onclick=()=>showSaved(initial);
el('repeat').onclick=()=>showSaved(repeat);
el('other').onclick=()=>{
 const prev=el('seed').validity.valid?el('seed').valueAsNumber:0;
 el('seed').value=(prev+1+Math.floor(Math.random()*999999999))%1000000000;
 el('status').textContent='New seed selected. Run all phases to update the chart.';
};
el('form').onsubmit=e=>{
 e.preventDefault();const seed=+el('seed').value;
 const bar=el('advance');bar.hidden=false;bar.value=0;el('stop').hidden=false;
 for(const x of el('form').elements)x.disabled=true;
 el('status').textContent='Training 64 sets of models. Previous results remain visible until the run finishes.';
 let worker;
 const fail=()=>{worker?.terminate();ready('Run failed. Use the Node command in README.md. Previous results remain visible.')};
 try{
  const url=workerUrl||URL.createObjectURL(new Blob([el('source').textContent+'\nself.onmessage=e=>postMessage(AR14.run(e.data,null,n=>postMessage(n)))'],{type:'text/javascript'}));
  worker=new Worker(url);if(!workerUrl) URL.revokeObjectURL(url);
  worker.onerror=fail;worker.onmessageerror=fail;
  el('stop').onclick=()=>{worker.terminate();ready('Run stopped. Previous results remain visible.');};
  worker.onmessage=({data})=>{
   if(typeof data==='number'){bar.value=data;el('status').textContent='Training and testing · '+data+' / 64 sets';return}
   result=data;worker.terminate();ready('All three phases complete. Results updated.')
  };
  worker.postMessage(seed);
 }catch{fail()}
};
function save(ext,body){
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([body],{type:ext==='csv'?'text/csv':'application/json'}));a.download='AR14-'+result.seed+'.'+ext;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
el('csv').onclick=()=>save('csv','metric,model,condition,step,percent\n'+Object.entries(result.rates).map(([k,v])=>k.replaceAll('/',',')+','+v).join('\n')+'\n');
el('json').onclick=()=>save('json',JSON.stringify(result,null,2));
function openPhase(){
 const index=['#phase-a','#phase-b','#phase-c'].indexOf(location.hash);
 select(Math.max(index,0));
}
window.addEventListener('hashchange',openPhase);
openPhase();showSaved(initial);
})();
