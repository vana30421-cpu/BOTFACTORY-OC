#!/usr/bin/env node
// Ищет заглушки и незаконченные тексты в BotFACTORY Creator.
// Использование: node tools/scan-placeholders.cjs [путь к creatorbot_topup_fixed.js]
const fs = require('fs');
const file = process.argv[2] || '/mnt/archil/buffy/work/bf-deploy/creatorbot_topup_fixed.js';
const src = fs.readFileSync(file, 'utf8');
const patterns = [
  /в разработке/gi,
  /скоро будем/gi,
  /TODO/gi,
  /будет добавлено/gi,
  /временно недоступно/gi,
  /placeholder/gi,
];
let total = 0;
for (const re of patterns) {
  const m = src.match(re) || [];
  if (m.length) console.log(re.source + ': ' + m.length);
  total += m.length;
}
console.log('итого заглушек: ' + total);
