#!/usr/bin/env node
// Проверяет тексты казино-шаблона #28: ищет заглушки и устаревшие фразы.
const fs = require('fs');
const file = process.argv[2] || '/mnt/archil/buffy/work/bf-deploy/creatorbot_topup_fixed.js';
const src = fs.readFileSync(file, 'utf8');
// Только casino-секция: от showGames до начала ml_*-секции.
const a = src.indexOf('const showGames');
const b = src.indexOf('if (cbData === "ml_admin"');
const slice = (a > 0 && b > a) ? src.slice(a, b) : src;
const bad = [/в разработке/gi, /скоро будет/gi, /будет добавлено/gi, /placeholder/gi];
let total = 0;
for (const re of bad) { const m = slice.match(re) || []; if (m.length) console.log(re.source + ': ' + m.length); total += m.length; }
console.log('казино: заглушек ' + total);
process.exit(total === 0 ? 0 : 1);
