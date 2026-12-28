// AR-13, browser implementation of studies/ar13/simulate.py. Runs in a worker.
// Match Python Random for the lab's nonnegative single-word simulation seeds.
"use strict";
class Stream {
  constructor(seed) {
    const t = this.t = new Uint32Array(624);
    t[0] = 19650218;
    const mix = (i, n) => Math.imul(t[i-1] ^ (t[i-1] >>> 30), n);
    for (let i=1; i<624; i++) t[i] = mix(i,1812433253) + i;
    let i=1;
    for (const [rounds, factor] of [[624,1664525],[623,1566083941]]) {
      for (let j=0; j<rounds; j++) {
        t[i] = (t[i] ^ mix(i,factor)) + (rounds===624 ? seed : -i);
        if (++i===624) { t[0]=t[623]; i=1; }
      }
    }
    t[0]=0x80000000;
    this.index=624;
  }
  word() {
    if (this.index===624) {
      const t=this.t;
      for (let i=0;i<624;i++) {
        const y=(t[i] & 0x80000000) | (t[(i+1)%624] & 0x7fffffff);
        t[i]=t[(i+397)%624] ^ (y>>>1) ^ ((y&1) ? 0x9908b0df : 0);
      }
      this.index=0;
    }
    let x=this.t[this.index++];
    x ^= x>>>11;
    x ^= (x<<7) & 0x9d2c5680;
    x ^= (x<<15) & 0xefc60000;
    return (x ^ (x>>>18))>>>0;
  }
  below(limit) {
    let n;
    do { n=this.word() >>> Math.clz32(limit); } while(n>=limit);
    return n;
  }
  fraction() {
    return ((this.word()>>>5)*67108864+(this.word()>>>6))/9007199254740992;
  }
  shuffle(a) {
    for(let i=a.length-1;i>0;i--) {
      const j=this.below(i+1);
      [a[j],a[i]]=[a[i],a[j]];
    }
    return a;
  }
}

const arms=['A','B','C','D','U','L','S'];
const modes=['exact','variation','stress','novel'];
const indices=[0,1,2,3,4,5,6,7];
const distance=(x,y)=>Math.sqrt(x.reduce((s,v,i)=>s+(v-y[i])**2,0)/4)/1000;
function signals(r) {
  const keys=[];
  while (keys.length<9) {
    const x=Array.from({length:4},()=>150+r.below(701));
    if (keys.every(k=>distance(x,k)>=.05)) keys.push(x);
  }
  return keys;
}
const vary=(x,a,r)=>x.map(v=>Math.max(0,Math.min(1000,v+r.below(2*a+1)-a)));
function retrieve(keys,labels,x,omit=-1) {
  return indices.filter(i=>i!==omit).map(i=>[i,distance(keys[i],x)])
    .sort((a,b)=>a[1]-b[1]).slice(0,3)
    .map(([i,d])=>[i,labels[i]*Math.exp(-.5*(d/.12)**2)]);
}
const dot=(w,hits)=>hits.reduce((s,hit,i)=>s+w[i]*hit[1],0);
function train(seed) {
  const r=new Stream(seed), examples=[], w=[0,0,0];
  for(let g=0;g<500;g++) {
    const keys=signals(r).slice(0,8), labels=indices.map(()=>r.below(2)?1:-1);
    keys.forEach((x,i)=>examples.push([retrieve(keys,labels,vary(x,100,r)),labels[i]]));
  }
  for(let pass=0;pass<8;pass++) {
    for(const [hits,target] of r.shuffle(examples)) {
      const update=.04*target/(1+Math.exp(target*dot(w,hits)));
      hits.forEach((hit,j)=>w[j]+=update*hit[1]);
    }
  }
  return w;
}
function makeSet(seed) {
  const r=new Stream(seed),keys=signals(r), novel=[keys.pop()];
  const labels=r.shuffle([1,1,1,1,-1,-1,-1,-1]);
  const permutation=r.shuffle([...indices]);
  const unrelated=indices.map(i=>indices.filter(j=>i!==j)[r.below(7)]);
  const [exact,variation,stress]=[0,100,250].map(a=>keys.map(x=>vary(x,a,r)));
  return {seed,keys,labels,permutation,unrelated,probes:{exact,variation,stress,novel}};
}
function bootstrap(values,seed) {
  const r=new Stream(seed+2), draws=new Float64Array(10000);
  for(let b=0;b<draws.length;b++) {
    let sum=0;
    for(let j=0;j<100;j++) sum+=values[Math.floor(r.fraction()*100)];
    draws[b]=sum/100;
  }
  draws.sort();
  return [draws[250],draws[9749]];
}
function run(seed) {
  const weights=train(seed);
  const sets=Array.from({length:100},(_,g)=>makeSet(seed+100+g));
  const tasks=[];
  for(let g=0;g<100;g++) for(const mode of modes) {
    sets[g].probes[mode].forEach((_,i)=>{
      for(const h of [1,-1]) for(const a of arms) tasks.push([g,mode,i,h,a]);
    });
  }
  const decisions={},csv=['group,mode,cue,history,arm,x0,x1,x2,x3,removed,closest_retrieved,choice,expected,correct'];
  const action=v=>v>0?'pause':'continue';
  const blank=()=>Object.fromEntries(arms.map(a=>[a,0]));
  const pauses=blank();
  for (const [g,m,i,h,a] of new Stream(seed+1).shuffle(tasks)) {
    const c=sets[g], x=c.probes[m][i], novel=m==='novel';
    const omit=novel?-1:a==='D'?i:a==='U'?c.unrelated[i]:-1;
    const labels=indices.map(j=>h*c.labels[a==='S'?c.permutation[j]:j]);
    const hits=a==='A'?[]:retrieve(c.keys,labels,x,omit);
    const score=a==='B'?0:a==='L'?hits[0][1]:dot(weights,hits);
    const choice=action(score), target=novel?'':action(h*c.labels[i]);
    const id=[g,m,i,a].join('/');
    const pair=decisions[id]??=[null,null];
    const closest=hits[0]?.[0]??null;
    pair[h===1?0:1]={choice,target,closest};
    if(novel && choice==='pause') pauses[a]++;
    csv.push([g,m,novel?'new':i,h,a,...x,omit<0?'':omit,closest,choice,target,
      novel?'':Number(choice===target)].join(','));
  }
  const results={};
  for(const m of modes.slice(0,3)) {
    const successes=blank(), deltas=[];
    for(let g=0;g<100;g++) {
      const row=blank();
      for(const i of indices) for(const a of arms) {
        if(decisions[[g,m,i,a].join('/')].every(d=>d.choice===d.target)) {
          row[a]++; successes[a]++;
        }
      }
      deltas.push((row.C-row.D)*12.5);
    }
    results[m]={pairs:800, successes, c_minus_d_pp:(successes.C-successes.D)/8,
                ci95_pp:bootstrap(deltas,seed)};
  }
  results.novel=Object.fromEntries(arms.map(a=>[a,{pauses:pauses[a],trials:200}]));
  return {seed,weights,sets,decisions,results,csv:csv.join('\n')+'\n'};
}
self.onmessage=({data:seed})=>{
  if(!Number.isInteger(seed)||seed<0||seed>999999999) throw Error('Invalid experiment seed');
  self.postMessage(run(seed));
};
