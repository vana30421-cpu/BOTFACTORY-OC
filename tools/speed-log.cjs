#!/usr/bin/env node
// Запись скорости блока в журнал роста. Использование: node tools/speed-log.cjs <функций> <минут>
const fs = require('fs');
const path = require('path');
if (!process.argv[2]) {
  console.error('Укажи число функций блока: node tools/speed-log.cjs <функций> [минут]');
  process.exit(2);
}
const features = Number(process.argv[2]);
const minutes = Number(process.argv[3] || 15);
const perHour = minutes > 0 ? Math.round((features * 60) / minutes) : 0;
const now = new Date();
const day = now.toISOString().slice(0, 10);
const hm = now.toISOString().slice(11, 16);
const dir = path.join(__dirname, '..', 'ai', 'memory', 'growth');
fs.mkdirSync(dir, { recursive: true });
const file = path.join(dir, `${day}.md`);
const prev = fs.existsSync(file) ? fs.readFileSync(file, 'utf8') : '';
const last = [...prev.matchAll(/скорость (\d+) задач\/час/g)].pop();
const delta = last ? perHour - Number(last[1]) : null;
fs.appendFileSync(file, `\n## ${hm} (speed-log)\n- Блок ${minutes} мин: ${features} функций, скорость ${perHour} задач/час${delta === null ? '' : `, к прошлому ${delta >= 0 ? '+' : ''}${delta}`}.\n`);
console.log(`скорость ${perHour} задач/час, записано в ${file}`);
