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

self.onmessage=e=>postMessage(AR14.run(e.data,null,n=>postMessage(n)));
