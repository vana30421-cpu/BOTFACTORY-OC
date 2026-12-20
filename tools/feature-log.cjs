#!/usr/bin/env node
// Считает видимые функции по журналам циклов: строки с « — » в списках изменений.
const fs=require('fs'),p=require('path');
const dir=p.join(__dirname,'..','ai','memory','cycles');
const files=fs.readdirSync(dir).filter(f=>f.endsWith('.md')).sort();
const rows=files.map(f=>{
  const t=fs.readFileSync(p.join(dir,f),'utf8');
  const n=(t.match(/^- `.+?:\d+` — /gm)||[]).length + (t.match(/^- [А-ЯA-Z].+?: /gm)||[]).length*0;
  return {file:f, funcs:n};
});
const last=rows.slice(-8);
const perHour=last.reduce((a,b)=>a+b.funcs,0)/(last.length*0.25);
console.log(JSON.stringify({blocks:last, perHour:Math.round(perHour*10)/10},null,0));
