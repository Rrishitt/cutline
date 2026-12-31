const fs=require('fs'),read=p=>fs.readFileSync(p,'utf8').replace(/^\uFEFF/,'').trim();
const [h,...rows]=read('experiments.csv').split(/\r?\n/).map(s=>s.split(','));
const data=rows.map(row=>Object.fromEntries(h.map((k,i)=>[k,isNaN(+row[i])?row[i]:+row[i]])));
fs.mkdirSync('dist',{recursive:true});
fs.writeFileSync('index.html',read('layout.html').replace('/*ENGINE*/',()=>read('engine.js')).replace('/*STUDY*/',JSON.stringify(data)));

