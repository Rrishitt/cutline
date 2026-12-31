const {trial,simulate,defaults,policies}=require('./engine');
const fs=require('node:fs');
function csv(file,rows){
 let keys=Object.keys(rows[0]);
 fs.writeFileSync(file,[keys.join(','),...rows.map(r=>keys.map(k=>typeof r[k]==='number'?+r[k].toFixed(4):r[k]).join(','))].join('\n'))
}
let results=[];
function run(label,changes,n){
 const opts={...defaults,...changes},data=trial(opts,n);
 for(let row of data)results.push({label,n,...opts,...row});
 csv('experiments.csv',results);console.log(label,data.map(x=>[Math.round(x.profit),Math.round(x.made),x.both]))
}
for(let risk of [-30,-20,-15,-10,0,10])run('development',{risk},100);
run('validation',{seed:10001},500);
for(let [label,changes] of Object.entries({slump:{shock:-30},boom:{shock:30},slow:{lead:4},expensive:{premium:40},competition:{rival:25},volatile:{vol:60}}))run(label,{seed:20001,...changes},100);
csv('ledger.csv',policies.flatMap(p=>simulate(defaults,p,true).rows));

