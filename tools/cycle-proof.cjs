#!/usr/bin/env node
// Печатает последние циклы из PROOF.md и скорость задач/час. Использование: node tools/cycle-proof.cjs [N]
const fs = require('fs');
const p = 'ai/orchestration/dept-reports/PROOF.md';
if (!fs.existsSync(p)) { console.log('PROOF.md нет'); process.exit(1); }
const rows = fs.readFileSync(p, 'utf8').split('\n').filter(l => l.startsWith('| 20'));
const n = Number(process.argv[2] || 4);
const tail = rows.slice(-n);
console.log(tail.join('\n'));
const parse = l => { const c = l.split('|').map(s => s.trim()).filter(Boolean); return { d: c[0], deps: c[1], tasks: c[2] }; }; // c[2] = находок
const last = parse(tail[tail.length - 1]);
const minutes = n > 1 ? (new Date(last.d.replace(' ', 'T') + ':00+03:00') - new Date(parse(tail[0]).d.replace(' ', 'T') + ':00+03:00')) / 60000 : 15;
const tasks = tail.reduce((s, l) => s + Number(parse(l).tasks), 0);
console.log(`\nциклов: ${tail.length}, задач: ${tasks}, средний интервал: ${(minutes / Math.max(tail.length - 1, 1)).toFixed(1)} мин`);
console.log(`скорость: ${Math.round(tasks / (minutes || 15) * 60)} задач / час`);
