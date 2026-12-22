#!/usr/bin/env node
// Сканирует кнопки и обработчики: находит callback_data, у которых нет ветки в обработчике.
const fs = require('node:fs');
const path = require('node:path');
const src = fs.readFileSync(path.join(__dirname, '..', '..', 'bf-deploy', 'creatorbot_topup_fixed.js'), 'utf8');
// 1) все литеральные callback_data из кнопок
const used = new Set();
const re = /callback_data:\s*[`'"]([A-Za-z0-9_]+)/g;
let m;
while ((m = re.exec(src))) used.add(m[1].replace(/\$\{?.*$/, ''));
// 2) чем обработчик проверяет cbData
const handled = [];
const re2 = /cbData(?:\s*\.\s*(?:startsWith|indexOf)\(\s*|===?\s*|==')([`'"])([A-Za-z0-9_]+)/g;
while ((m = re2.exec(src))) handled.push(m[2]);
const re3 = /cbData\s*===\s*"([A-Za-z0-9_]+)"/g;
while ((m = re3.exec(src))) handled.push(m[1]);

// дополнительные шаблоны обработки: update.callback_query.data.startsWith, одинарные кавычки, regex .match
const raw = src;
const re4 = /callback_query\.data\.(?:startsWith|indexOf)\(\s*["'`]([A-Za-z0-9_]+)/g;
while ((m = re4.exec(raw))) handled.push(m[1]);
const re5 = /cbData\s*===\s*'([A-Za-z0-9_]+)'/g;
while ((m = re5.exec(raw))) handled.push(m[1]);
const re6 = /cbData\.match\(\/\^([A-Za-z0-9_]+)/g;
while ((m = re6.exec(raw))) handled.push(m[1]);

function isHandled(cb) {
  const base = cb.replace(/_?\d+$/, '');
  return handled.some(h => h === cb || cb.startsWith(h) || h.startsWith(base) || base === h.replace(/_\d+$/, ''));
}
const missing = [...used].filter(cb => !isHandled(cb)).sort();
console.log(`CALLBACKS used=${used.size} handled_patterns=${new Set(handled).size} missing=${missing.length}`);
if (process.argv.includes('--list')) console.log(missing.join(' '));
