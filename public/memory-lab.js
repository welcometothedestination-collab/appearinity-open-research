// AR-14. Synthetic trials. Same engine for the browser and the Node CLI.
'use strict';
const AR14 = (() => {
  const names = {A:'No memory',B:'Equal memory',C:'Reward only',D:'Reward + valence',
    E:'Add intensity',F:'Add relevance',G:'Shuffled tags'};
  const models=Object.keys(names);
  const context=['Linked','Independent','Reset'];
  const N=64, K=512, trials=64, moodTrials=256;
  const checkpoints=[100,1000,10000], delays=[0,1,3,5,10,20];
  const gaps=[0,1,10,20,40,60,90];
  const lags=[0,5,20,50,100];
  const sigmoid=x=>1/(1+Math.exp(-x));
  const sum=xs=>xs.reduce((s,x)=>s+x,0);
  const avg=xs=>sum(xs)/xs.length;
  function random(seed) {
    let x=seed>>>0;
    return ()=>{
      x=(x+0x6D2B79F5)>>>0;
      let t=Math.imul(x^(x>>>15),x|1);
      t^=t+Math.imul(t^(t>>>7),t|61);
      return (((t^(t>>>14))>>>0)+.5)/4294967296;
    };
  }
  function shuffle(a,r) {
    for(let i=a.length-1;i>0;i--){
      const j=Math.floor(r()*(i+1));
      [a[j],a[i]]=[a[i],a[j]];
    }
    return a;
  }
  const signed=r=>r()<.5?1:-1;
  const observe=(y,q,r)=>r()<q?y:-y;
  const dot=(w,x)=>w[0]*x[0]+w[1]*x[1]+w[2]*x[2]+w[3]*x[3];
  const zeros=()=>[0,0,0,0];
  // Four nested fits share examples. G uses the identical F fit with reassigned tags.
  function nested(){
    const w=Array.from({length:4},zeros);
    return {w,learn(x,y,eta){
      for(let d=0;d<4;d++){
        const v=w[d],step=eta*((y+1)/2-sigmoid(dot(v,x)));
        for(let j=0;j<=d;j++) v[j]+=step*x[j];
      }
    }};
  }
  function train(seed) {
    const r=random(seed), keep=nested(), act=nested();
    let linked=0,independent=0;
    for(let t=0;t<24000;t++){
      const rate=.08/(1+t/1500);
      // A. A future opportunity is worth inspecting or not. Each cue is noisy.
      const y=signed(r);
      keep.learn([.62,.72,.68,.66].map(q=>observe(y,q,r)),y,rate);
      // B/C. An outcome is beneficial or costly, with two fallible predictors.
      const good=signed(r),reward=observe(good,.72,r),i=signed(r),p=signed(r);
      const v=r()<.2?0:observe(good,.60+.09*(i>0)+.08*(p>0),r);
      act.learn([reward,v,v*i,v*p],good,rate);
      // Separate context experiment. Identical input distribution, different targets.
      const regime=signed(r);
      let state=0;
      for(let n=0;n<100;n++) state=.9*state+.1*observe(regime,.8,r);
      linked+=rate*((observe(regime,.78,r)+1)/2-sigmoid(linked*state))*state;
      independent+=rate*((signed(r)+1)/2-sigmoid(independent*state))*state;
    }
    return {keep:keep.w,act:act.w,linked,independent};
  }
  const rank=m=>m==='G'?3:models.indexOf(m)-2;
  function memories(r,w,log) {
    // Each block has 800 neutral, 100 positive, 100 negative episodes.
    const events=[];
    for(let block=0;block<11;block++){
      const tags=shuffle(Array.from({length:1000},(_,j)=>[
        j<800?0:j<900?1:-1,j%2?1:-1,j%4<2?1:-1
      ]),r);
      const misplaced=shuffle(tags.slice(),r);
      for(let j=0;j<1000;j++){
        events.push({tags:tags[j],wrong:misplaced[j],reward:signed(r),
          key:-Math.log(r()),attention:r()});
      }
    }
    const first=events.slice(0,1000);
    // Secondary toy workload. An interrupt can deliver a correction but costs two ticks.
    const job=first.map(e=>{
      const [v,i,p]=e.tags;
      const chance=sigmoid(-2.5+1.4*Math.abs(v)+.6*i+.6*p);
      return {budget:10+Math.floor(5*r()),correction:r()<chance};
    });
    for(const m of models){
      const values=events.map(e=>{
        if(m==='A') return 0;
        if(m==='B') return .5;
        const [v,i,p]=m==='G'?e.wrong:e.tags;
        return sigmoid(dot(w.keep[rank(m)],[e.reward,v?1:-1,i,p]));
      });
      // Exponential race for a fixed capacity cache. No item is guaranteed a slot.
      const keys=events.map((e,j)=>values[j]?e.key/values[j]:Infinity);
      for(const delay of checkpoints){
        const threshold=m==='A'?-1:keys.slice(0,1000+delay).sort((a,b)=>a-b)[K-1];
        const group={neutral:[],positive:[],negative:[],intense:[],mild:[],personal:[],remote:[]};
        first.forEach((e,j)=>{
          const [v,i,p]=e.tags, remembered=keys[j]<=threshold;
          const inspect=remembered && e.attention<values[j];
          const item=[+remembered,+inspect];
          group[v===0?'neutral':v>0?'positive':'negative'].push(item);
          group[i>0?'intense':'mild'].push(item);
          group[p>0?'personal':'remote'].push(item);
        });
        if(delay===1000){
          const done=[],success=[],interrupted=[];
          first.forEach((e,j)=>{
            const read=keys[j]<=threshold && e.attention<values[j];
            const onTime=10+2*read<=job[j].budget;
            interrupted.push(+read);
            done.push(+onTime);
            success.push(+(onTime && (!job[j].correction||read)));
          });
          log('A','task',m,'completed',delay,done,0);
          log('A','task',m,'correct',delay,success,0);
          log('A','task',m,'interrupted',delay,interrupted,0);
        }
        // Groups overlap. Only valence bins enter the total decision counts.
        for(const [label,items] of Object.entries(group)){
          for(const [k,metric] of ['retained','interrupt'].entries()){
            log('A',metric,m,label,delay,items.map(x=>x[k]),k===0||items.length===500?0:items.length);
          }
        }
      }
    }
  }
  function experiments(r,w,log) {
    // Shared uniform draws across all models and both sides of a comparison.
    // Each pair of G probes is assigned an independent ordering of the two tags.
    function compare(phase,metric,step,conditions,history,alt,margin=0) {
      const u=Array.from({length:trials},r);
      const flip=Array.from({length:trials},()=>r()<.5);
      for(const m of models) for(let k=0;k<conditions.length;k++){
        const [reward,v,intensity,personal,meanReward]=history[k];
        const scores=u.map((draw,j)=>{
          const tag=m==='G'&&flip[j]?alt[k]:v;
          // Credit and blame are absent from the choice rule. Fitted evidence competes
          // with a known current option gap, measured in ten-point logit units.
          const evidence=m==='A'?0:m==='B'?w.act[0][0]*meanReward:
            dot(w.act[rank(m)],[reward,tag,tag*intensity,tag*personal]);
          return +(draw<sigmoid(evidence-margin/10));
        });
        log(phase,metric,m,conditions[k],step,scores,trials);
      }
    }
    // All tested sites now have equal value. Six new neutral-observation checkpoints.
    for(const t of delays){
      const decay=.8**t,mean=1/(1+t);
      compare('B','approach',t,['safe','harm'],
        [[decay,decay,1,1,mean],[-decay,-decay,1,1,-mean]],[-decay,decay]);
      compare('B','approach',t,['neutral','unexpected'],
        [[0,0,-1,-1,0],[0,0,1,-1,0]],[0,0]);
      // Same reward, opposing tags. Exposure and current outcomes held equal.
      compare('B','tag_only',t,['positive','negative'],
        [[0,decay,1,1,0],[0,-decay,1,1,0]],[-decay,decay]);
    }
    // Compare a candidate with a neutral alternative. Repeat without a help tag.
    for(const cost of [0,2,5,10,20]){
      compare('B','partner',cost,['help','plain'],
        [[0,1,1,1,0],[0,0,1,1,0]],[0,1],cost);
    }
    // Agent starts neutral, sees six errors then twenty accurate outcomes.
    let trace=0,total=0;
    for(let t=-6;t<=20;t++){
      if(t!==-6){
        const y=t<=0?-1:1;
        trace=.8*trace+.2*y;
        total+=y;
      }
      const average=t===-6?0:total/(t+6);
      compare('B','trust',t,['recovering','mirror'],
        [[trace,trace,1,1,average],[-trace,-trace,1,1,-average]],[-trace,trace]);
    }
    for(const gap of gaps){
      // Both current rewards are known. No reward prediction from the past is needed.
      compare('C','conflict',gap,['favorable','reverse'],
        [[0,2,1,1,0],[0,-2,1,1,0]],[-2,2],gap);
    }
    // Generalization to a new task. No tag about the test cue is supplied.
    const history=shuffle(Array.from({length:100},(_,j)=>j),r);
    const states={positive:0,mixed:0,negative:0};
    for(const j of history){
      states.positive=.9*states.positive+.1*(j<80?1:-1);
      states.negative=-states.positive;
      states.mixed=.9*states.mixed+.1*(j<50?1:-1);
    }
    for(const t of lags){
      const u=Array.from({length:moodTrials},r);
      for(const m of context) for(const [condition,state] of Object.entries(states)){
        const slope=m==='Linked'?w.linked:m==='Independent'?w.independent:0;
        const q=sigmoid(slope*state*.9**t);
        log('C','context',m,condition,t,u.map(x=>+(x<q)),moodTrials);
      }
    }
  }
  function run(seed,write,progress){
    const data={},weights=[],counts={A:0,B:0,C:0};
    for(let world=0;world<N;world++){
      const log=(phase,metric,m,label,step,bits,count)=>{
        const id=[metric,m,label,step].join('/');
        (data[id]??=[]).push(100*sum(bits)/bits.length);
        counts[phase]+=count;
        if(write) write([world,phase,metric,m,label,step,bits.length,sum(bits),count,bits.join('')]);
      };
      const base=(seed+world*1009)>>>0;
      const w=train(base);
      weights.push(w);
      memories(random(base+1),w,log);
      experiments(random(base+2),w,log);
      if(progress) progress(world+1,N);
    }
    const contrasts={};
    function diff(name,left,right){
      const values=data[left].map((v,i)=>v-data[right][i]);
      const r=random(seed+670000),sample=[];
      for(let rep=0;rep<5000;rep++){
        let total=0;
        for(let j=0;j<N;j++) total+=values[Math.floor(N*r())];
        sample.push(total/N);
      }
      sample.sort((a,b)=>a-b);
      contrasts[name]={left,right,pp:avg(values),lo:sample[124],hi:sample[4874]};
    }
    diff('retention','retained/F/positive/1000','retained/C/positive/1000');
    diff('priority','interrupt/F/intense/1000','interrupt/F/mild/1000');
    diff('personal','retained/F/personal/1000','retained/F/remote/1000');
    diff('neutralCost','retained/F/neutral/1000','retained/C/neutral/1000');
    diff('taskDone','task/F/completed/1000','task/C/completed/1000');
    diff('taskCorrect','task/F/correct/1000','task/C/correct/1000');
    diff('tag','tag_only/F/positive/0','tag_only/F/negative/0');
    diff('shuffled','tag_only/G/positive/0','tag_only/G/negative/0');
    diff('partner','partner/F/help/5','partner/F/plain/5');
    diff('conflict','conflict/F/favorable/20','conflict/C/favorable/20');
    diff('linked','context/Linked/positive/0','context/Linked/negative/0');
    diff('independent','context/Independent/positive/0','context/Independent/negative/0');
    diff('decayed','context/Linked/positive/50','context/Linked/negative/50');
    const rates=Object.fromEntries(Object.entries(data).map(([k,values])=>[k,avg(values)]));
    return {seed,worlds:N,counts,contrasts,rates,weights};
  }
  return {run,names,models,context,checkpoints,delays,gaps,lags};
})();
if(typeof module!=='undefined') module.exports=AR14;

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
