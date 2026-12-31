const {simulate,policies,likelihood,prior,update,survive,styles}=require('./engine');
const check=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
check(Math.abs(likelihood(2,1,true)-(1-2/Math.E))<1e-10);
check(Math.abs(likelihood(2,1,false)-.5/Math.E)<1e-10);
check.deepEqual(simulate(),simulate());
check.equal(survive(styles[0],22),Math.exp(-1));
let b=update(prior(.35),20,15,true);check(Math.abs(b.reduce((a,b)=>a+b)-1)<1e-10);
for(let p of policies)for(let o of [{},{lead:5,shock:-50,rival:35,premium:55,vol:70},{lead:1,shock:60,risk:20,vol:70}]){
 let x=simulate(o,p,true);
 check.equal(x.made,x.left+x.sold);
 check(Math.abs(x.profit-x.revenue+x.expense-x.recovery)<.001);
 check.equal(x.rows.length,384);
 for(let [i,r] of x.rows.entries()){
  check.equal(r.sales+r.closing,r.opening); check.equal(r.sales+r.lost,r.demand);
  check(r.order>=0&&r.arrival<=12&&r.closing>=0);
  if(i>=32){
   let prev=x.rows[i-32];check(r.markdown>=prev.markdown);
   let incoming=x.rows[i-32*(o.lead||2)];
   check.equal(r.opening,prev.closing+(incoming?.arrival===r.week?incoming.order:0))
  }
 }
}
check.deepEqual(simulate({},'Adaptive',true).rows.slice(0,128),simulate({shock:45,rival:25},'Adaptive',true).rows.slice(0,128));
const elements={baseline:{value:'Seasonal'}},document={getElementById:id=>elements[id]??={}};
const ctx=vm.createContext({document});
for(let m of fs.readFileSync('index.html','utf8').matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g))vm.runInContext(m[1],ctx);
for(let i=0;i<4;i++){vm.runInContext('tab='+i+';render()',ctx);check(elements.panel.innerHTML.length>500);check(!/NaN|undefined/.test(elements.panel.innerHTML))}
console.log('Passed accounting, stock flow, censoring, deterministic replay, shock isolation and four view smoke tests');

