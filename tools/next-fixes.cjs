#!/usr/bin/env node
// Печатает по одному открытому пункту находок на департамент для следующего блока правок.
// Запуск: node tools/next-fixes.cjs
const fs = require('fs');
const path = require('path');
const dir = 'ai/orchestration/dept-reports';
let n = 0;
for (const f of fs.readdirSync(dir).filter(x => x.endsWith('.md')).sort()) {
  const dept = f.replace('.md', '');
  const t = fs.readFileSync(path.join(dir, f), 'utf8');
  const m = t.split('## Находки') [1] || '';
  const line = m.split('\n').map(s => s.trim()).find(s => s.startsWith('- '));
  if (line) { console.log(`${dept}: ${line.slice(2, 140)}`); n++; }
}
console.log(`\nдепартаментов с находкой: ${n}/20`);
