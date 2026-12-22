#!/usr/bin/env node
// Защита от повтора: Telegram отклоняет кнопки с url и style одновременно.
// Ищем файл Creator и падаем, если такая кнопка снова появится.
const fs = require('node:fs');
const path = require('node:path');
const candidates = [
  path.join(__dirname, '..', '..', 'bf-deploy', 'creatorbot_topup_fixed.js'),
  path.join(__dirname, '..', 'creatorbot_topup_fixed.js'),
];
const file = candidates.find(f => fs.existsSync(f));
if (!file) { console.log('SKIP: файл Creator не найден'); process.exit(0); }
const src = fs.readFileSync(file, 'utf8');
const lines = src.split('\n');
const bad = [];
lines.forEach((line, i) => {
  if (/url:\s*[^,}]+,\s*style:\s*"/.test(line)) bad.push(i + 1);
});
if (bad.length) {
  console.log('ALERT: url + style в строках ' + bad.join(', '));
  process.exit(1);
}
console.log('OK: url-кнопки без style, строк ' + lines.length);
