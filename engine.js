"use strict";
const styles=[
 ['Box tee',1290,440,32,22,1.6,0,'#a8b6ae'],
 ['Rib tank',990,340,28,11,1.9,-.04,'#e1c09e'],
 ['Wide jean',2990,1180,17,20,1.4,.02,'#54738a'],
 ['Cargo pant',2590,1040,18,9,2.2,.03,'#838569'],
 ['Linen shirt',2290,885,23,15,1.7,-.03,'#e6decc'],
 ['Satin blouse',1990,760,16,8,2.4,.05,'#be7862'],
 ['City dress',3490,1390,13,12,1.9,.01,'#683e50'],
 ['Slip dress',2790,1120,16,7,2.1,.04,'#404850']
].map(([name,p,c,base,life,e,g,color],id)=>({name,p,c,base,life,e,g,color,id}));
const stores=['Saket','Gurugram','Noida','Rajouri'], W=12;
const defaults={seed:41,lead:2,risk:-15,shock:0,rival:0,premium:12,vol:35};
function rng(seed){
 let x=seed|0;
 return ()=>{x=x+0x6D2B79F5|0;let z=Math.imul(x^x>>>15,1|x);z=z+Math.imul(z^z>>>7,61|z)^z;return ((z^z>>>14)>>>0)/4294967296}
}
const normal=r=>Math.sqrt(-2*Math.log(1-r()))*Math.cos(6.283185*r());
const sum=a=>a.reduce((s,x)=>s+x,0), avg=a=>sum(a)/a.length;
const quant=(a,q)=>a.slice().sort((a,b)=>a-b)[Math.floor(q*(a.length-1))];
const survive=(s,t)=>Math.exp(-((t/s.life)**2));
function exposure(s,j,t,d,o){
 const event=t>=4;
 return s.base*[1.22,1.07,.94,.77][j]*(1+.15*Math.cos(j*2+s.id))*
 (1+.25*Math.cos((t-6)*.62+s.id*.23))*Math.exp(s.g*t)*
 ((1-d)/(1-(event?o.rival/100:0)))**(-s.e)*(event?1+o.shock/100:1)
}
// Discrete prior for local demand multipliers. Stockouts contribute a tail probability.
const grid=[.1,.25,.4,.55,.7,.85,1,1.2,1.45,1.75,2.1,2.6,3.3,4.2,5.5];
function prior(v){
 let a=grid.map(x=>Math.exp(-.5*((Math.log(x)+v*v/2)/v)**2));
 return a.map(x=>x/sum(a))
}
const lf=[0];for(let k=1;k<2000;k++)lf[k]=lf[k-1]+Math.log(k);
function likelihood(k,m,censored){
 if(!k&&censored)return 1;
 let pm=Math.exp(k*Math.log(m)-m-(lf[k]??Infinity));
 if(!censored)return pm;
 if(k>m){
  let p=pm;for(let i=k+1;i<k+500&&pm>1e-14*p;i++){pm*=m/i;p+=pm}return p
 }
 let p=0;for(let i=k;i>0;i--){pm*=i/m;p+=pm}return Math.max(0,1-p)
}
function update(a,k,m,censored){
 let b=a.map((x,i)=>x*Math.max(1e-60,likelihood(k,grid[i]*m,censored)));
 let total=sum(b);return b.map(x=>x/total)
}
function draw(a,u){for(let i=0;i<a.length;i++)if((u-=a[i])<=0)return grid[i];return grid.at(-1)}
function poisson(m,r){let n=0;while((m+=Math.log(1-r()))>0)n++;return n}
function paths(s,j,t,b,o){
 // Forecast conditional on current appeal. Future obsolescence is a hazard.
 let known={...o,shock:t>=4?o.shock:0,rival:t>=4?o.rival:0}; let means=Array.from({length:W-t},(_,a)=>exposure(s,j,t+a,0,known)),survival=means.map((_,a)=>survive(s,t+a)/survive(s,t)); let r=rng(7651+t*511+j*37+s.id*919),h=Math.min(W-t,o.lead+1);
 return Array.from({length:32},(_,i)=>{
  let f=draw(b,(i+r())/32),u=r(),total=0,near=0;
  for(let a=t;a<W;a++){
   let m=means[a-t]*f*
    (u<=survival[a-t]?1:.14);
   let n=Math.max(0,Math.round(m+normal(r)*Math.sqrt(m)));
   total+=n;if(a<t+h)near+=n
  }
  return {near,total}
 })
}
function price(s,stock,previous,sc,t){
 // Compare liquidation values under permanent markdowns.
 let best=-Infinity,choice=previous;
 for(let d of [0,.15,.3,.45]){
  if(d<previous)continue;
  let value=0;
  for(let {total} of sc){
   let sales=Math.min(stock,total*(1-d)**(-s.e));
   value+=sales*s.p*(1-d)+(stock-sales)*(.15*s.c-4*(W-t))
  }
  if(value>best){best=value;choice=d}
 }
 return choice
}
function simulate(options={},policy='Adaptive',detail=false){
 const o={...defaults,...options},r=rng(o.seed),rows=[],weekly=[],v=o.vol/100;
 let trend=styles.map(s=>({death:s.life*Math.sqrt(-Math.log(1-r())),z:normal(r)}));
 let cells=styles.flatMap(s=>stores.map((store,j)=>({
  s,j,store,stock:0,discount:0,b:prior(v),pipeline:Array(W+1).fill(0),closed:false,
  factor:Math.exp(v*(.8*trend[s.id].z+.6*normal(r))-v*v/2),history:[]
 })));
 let profit=0,made=0,sold=0,lost=0,left=0,revenue=0,expense=0,recovery=0,initial=0;
 for(let t=0;t<W;t++){
  let before=profit,orders=0,units=0;
  for(let x of cells)x.stock+=x.pipeline[t];
  for(let [i,x] of cells.entries()){
   let {s,j,store}=x,start=x.stock,old=x.discount;
   let pipeline=sum(x.pipeline.slice(t+1)),q=0,target=0,lo=0,hi=0;
   let cost=s.c*(t?1+o.premium/100:1);
   let exp=(a)=>exposure(s,j,a,0,{...o,shock:t>=4?o.shock:0,rival:t>=4?o.rival:0});
   if(policy==='Adaptive'){
    let sc=paths(s,j,t,x.b,o),near=sc.map(z=>z.near);
    lo=quant(near,.1);hi=quant(near,.9);
    let fractile=Math.max(.05,Math.min(.98,(s.p-cost)/(s.p-.15*s.c)+o.risk/100));
    target=quant(near,fractile);
    if(t>=3&&avg(sc.map(z=>z.total))*(s.p-cost)<1800)x.closed=true;
    if(!x.closed&&t+o.lead<W&&!old)q=Math.max(0,target-start-pipeline);
    if(t>=2&&start+pipeline>0){
     x.discount=price(s,start+pipeline,old,sc,t);
     if(x.discount)q=0
    }
   }else{
    if(policy==='Seasonal'){
     if(!t)q=Math.round(sum(Array.from({length:W},(_,a)=>exp(a)*(.14+.86*survive(s,a)))));
    }else if(t+o.lead<W&&t<8){
     target=Math.ceil((t?avg(x.history.slice(-3)):exp(0))*(o.lead+1)*1.15);
     q=Math.max(0,target-start-pipeline)
    }
    x.discount=t>=10?.3:t>=8?.15:0
   }
   if(!t)x.stock+=q;else if(q)x.pipeline[t+o.lead]+=q;
   x.plan={q,target,lo,hi,cost,opening:x.stock,incoming:pipeline,old}
  }
  for(let [i,x] of cells.entries()){
   let {s,j,store,discount:d,plan:{q,target,lo,hi,cost,opening,incoming,old}}=x;
   let y=cells[(s.id^1)*stores.length+j];
   let m=exposure(s,j,t,d,o)*(y.plan.opening===0?1.12:1-.35*y.discount);
   let demand=poisson(m*x.factor*(t>=trend[s.id].death?.14:1),rng(o.seed*13733+t*1031+i*17));
   let sales=Math.min(opening,demand);x.stock-=sales;x.history.push(sales);
   if(policy==='Adaptive'&&opening){
    x.b=update(x.b,sales,m,!x.stock);
    // Small probability of a regime change each review.
    let fresh=prior(v);x.b=x.b.map((a,k)=>.96*a+.04*fresh[k])
   }
   let rev=sales*s.p*(1-d),pay=q*cost+4*x.stock,sal=t===W-1?.15*s.c*x.stock:0;
   let contribution=rev-pay+sal;
   profit+=contribution;made+=q;if(!t)initial+=q;sold+=sales;lost+=demand-sales;
   revenue+=rev;expense+=pay;recovery+=sal;orders+=q;units+=sales;
   if(detail)rows.push({policy,week:t+1,style:s.name,store,opening,incoming,order:q,arrival:q?(t?t+o.lead+1:1):0,
    low:lo,target,high:hi,markdown:Math.round(100*d),demand,sales,lost:demand-sales,closing:x.stock,
    action:!t?'Launch':x.closed?'Discontinue':d>old?'Mark down':q?'Reorder':d?'Clearance':t+o.lead>=W?'Run out':'Hold',
    revenue:rev,expense:pay,recovery:sal,profit:contribution})
  }
  left=sum(cells.map(x=>x.stock));weekly.push({week:t+1,profit,net:profit-before,stock:left,orders,units})
 }
 return {policy,profit,made,sold,left,lost,revenue,expense,recovery,initial,weekly,rows}
}
const policies=['Adaptive','Seasonal','Reactive'];
function trial(o,n=100){
 let runs=Array.from({length:n},(_,i)=>policies.map(p=>simulate({...o,seed:(o.seed||41)+i},p)));
 return policies.map((policy,k)=>{
  let results=runs.map(a=>a[k]),d=runs.map(a=>a[0].profit-a[k].profit),mu=avg(d);
  let margin=1.96*Math.sqrt(sum(d.map(x=>(x-mu)**2))/(n*(n-1)));
  return {policy,...Object.fromEntries(['profit','made','initial','left','lost','sold','revenue','expense','recovery'].map(key=>[key,avg(results.map(a=>a[key]))])),
   p10:quant(results.map(a=>a.profit),.1),gap:mu,margin,both:runs.filter(a=>a[0].profit>a[k].profit&&a[0].made<a[k].made).length/n}
 })
}
if(typeof module!=='undefined')module.exports={simulate,trial,defaults,policies,likelihood,prior,update,draw,survive,styles,stores,paths};

