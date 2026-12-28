(() => {
  'use strict';
  const workerUrl=document.currentScript.dataset.worker;
  const el=id=>document.getElementById(id);
  const reference=JSON.parse(el('reference').textContent);
  const {arms}=reference.settings;
  const form=el('generate'), seed=el('seed'), group=el('set'), cue=el('cue'), arm=el('arm');
  let active=null, mode='exact';
  for(let i=0;i<100;i++) group.add(new Option(i+1,i));
  for(let i=0;i<8;i++) cue.add(new Option(i+1,i));
  cue.add(new Option('New','new'));
  Object.entries(arms).forEach(([id,title])=>arm.add(new Option(id+' · '+title,id)));
  arm.value='C'; cue.value='2';

  function replay() {
    if(!active) return;
    const g=+group.value, isNew=cue.value==='new';
    const m=isNew?'novel':mode, i=isNew?0:+cue.value;
    const pair=active.decisions[[g,m,i,arm.value].join('/')];
    el('inputcode').textContent='Input  [ '+active.sets[g].probes[m][i].join(' · ')+' ]';
    el('twins').innerHTML=pair.map((d,k)=>
      '<div><span class="idx">History '+(k+1)+'</span><strong>'+d.choice+'</strong>'+
      'Expected · '+(d.target||'Unscored')+'<br>Closest memory · '+(d.closest===null?'None':d.closest+1)+'</div>').join('');
    el('verdict').textContent=isNew?'Unfamiliar signal. There is no correct answer or target to remove.':
      pair.every(d=>d.choice===d.target)?'Pair passed. Both choices match their histories.':'Pair missed. At least one choice differs from its assignment.';
  }
  function display(next) {
    mode=next;
    const data=(active||reference).results[mode], hits=data.successes;
    el('origin').textContent=active?'Your run · Seed '+active.seed:'Published pilot · Seed 13001';
    document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===mode));
    el('bars').innerHTML=Object.entries(arms).map(([id,title])=>
      '<div data-arm="'+id+'" class="scoreline"><span>'+id+' · '+title+'</span>'+
      '<span class="track"><i style="width:'+100*hits[id]/data.pairs+'%"></i></span>'+
      '<b>'+hits[id]+' / '+data.pairs+'</b></div>').join('');
    el('gap').textContent='Memory visible (C) minus target removed (D) · '+data.c_minus_d_pp+
      ' percentage points. The 95% bootstrap interval spans '+data.ci95_pp.join(' to ')+' points.';
    el('finding').textContent=hits.C===hits.L?'The nearest lookup matched the trained model’s score.':
      'The trained model and nearest lookup differed by '+Math.abs(hits.C-hits.L)+' pairs.';
    replay();
  }
  function exportLink(id,ext,type,content) {
    const link=el(id);
    if(link.href) URL.revokeObjectURL(link.href);
    link.href=URL.createObjectURL(new Blob([content],{type}));
    link.download='ar13-'+active.seed+'.'+ext;
  }
  form.onsubmit=e=>{
    e.preventDefault();
    const value=seed.valueAsNumber;
    let worker;
    const finish=message=>{
      worker?.terminate();
      for(const control of form.elements) control.disabled=false;
      el('progress').textContent=message;
    };
    const failed=()=>finish('The run could not finish. Try again or use the Python download below.');
    try {
      for(const control of form.elements) control.disabled=true;
      el('progress').textContent='Training the model and testing both histories…';
      worker=new Worker(workerUrl);
      worker.onerror=failed;
      worker.onmessageerror=failed;
      worker.onmessage=({data})=>{
        active=data;
        el('inspect').hidden=false;
        el('exports').hidden=false;
        group.value='0';cue.value='2';arm.value='C';
        display('exact');
        exportLink('download','csv','text/csv',data.csv);
        const settings={...reference.settings,train_seed:value,shuffle_seed:value+1,bootstrap_seed:value+2,weights:data.weights};
        exportLink('summary','json','application/json',JSON.stringify({settings,results:data.results,sets:data.sets},null,2));
        finish('Run complete · 35,000 decisions. Download this run or inspect a pair below.');
      };
      worker.postMessage(value);
    } catch {failed();}
  };
  el('randomize').onclick=()=>{
    const previous=seed.validity.valid ? seed.valueAsNumber : 13001;
    seed.value=(previous+1+Math.floor(Math.random()*999999999))%1000000000;
  };
  el('resetseed').onclick=()=>{seed.value=13001;};
  document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>display(b.dataset.mode));
  [group,cue,arm].forEach(control=>control.onchange=replay);
  el('miss').onclick=()=>{
    for(const m of new Set([mode,'variation','stress','exact'])) {
      for(let g=0;g<100;g++) for(let i=0;i<8;i++) {
        if(active.decisions[[g,m,i,'C'].join('/')].some(d=>d.choice!==d.target)) {
          group.value=g;cue.value=i;arm.value='C';display(m);return;
        }
      }
    }
    el('verdict').textContent='No missed pairs in condition C for this seed.';
  };
  display('exact');
})();
