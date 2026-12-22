#!/usr/bin/env node
// Ищет ТОЛЬКО пользовательские заглушки в интерфейсе бота.
// Служебные placeholder-ы (SQL-параметры, атрибуты input) не считаются.
// Использование: node tools/scan-placeholders.cjs [путь к creatorbot_topup_fixed.js]
const fs = require('fs');
const argFile = process.argv[2] && !String(process.argv[2]).startsWith('-') ? process.argv[2] : null;
const file = argFile || '/mnt/archil/buffy/work/bf-deploy/creatorbot_topup_fixed.js';
const lines = fs.readFileSync(file, 'utf8').split('\n');

const uiPatterns = [
  /в разработке/i,
  /скоро будем/i,
  /будет добавлено/i,
  /скоро будет доступ/i,
  /временно недоступно/i,
];
const noise = [
  /placeholder=/,          // HTML-атрибут
  /const placeholders/,    // SQL IN (?)
  /map\(\(\) => ["']\?["']\)/,
  /placeholder\.workers\.dev/,
  /"Таблица" placeholder/,
];

const hits = [];
lines.forEach((line, i) => {
  if (noise.some((re) => re.test(line))) return;
  if (uiPatterns.some((re) => re.test(line))) hits.push({ n: i + 1, text: line.trim().slice(0, 120) });
});

console.log('заглушек в интерфейсе: ' + hits.length);
if (process.argv.includes('--list')) hits.forEach((h) => console.log('  строка ' + h.n + ': ' + h.text));
