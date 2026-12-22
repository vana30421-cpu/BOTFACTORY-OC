#!/usr/bin/env node
// Проверка экранов «Заработок» по creatorbot_topup_fixed.js: дубли и нули-заглушки.
const fs = require('fs');
const _fsp = require('node:fs');
const _p = require('node:path');
const _cand = [
  _p.join(__dirname, '..', '..', 'bf-deploy', 'creatorbot_topup_fixed.js'),
  _p.join(__dirname, '..', 'creatorbot_topup_fixed.js'),
  'creatorbot_topup_fixed.js',
];
const path = process.argv[2] || _cand.find(f => _fsp.existsSync(f)) || 'creatorbot_topup_fixed.js';
const src = fs.readFileSync(path, 'utf8');
const bad = [];
const earnStart = src.indexOf("Заработок");
if (earnStart === -1) bad.push("не найден экран «Заработок»");
if (src.includes("Задания провайдеров: подписки, просмотры")) bad.push("старая эмодзи-шапка вернулась");
for (const pat of ['"0.00 ₽"', "'0.00 ₽'"]) {
  const n = src.split(pat).length - 1;
  if (n > 3) bad.push(`нулей-заглушек «0.00 ₽» слишком много: ${n}`);
}
if (!src.includes('пока нет заданий')) bad.push('нет пустого состояния «пока нет заданий»');
if (!src.includes('earn_cat_sub_" + _pn')) bad.push('меню подписок снова без кнопок провайдеров');
if (!src.includes('if (_isCreatorAdmin && !_hasKey[p[0]])')) bad.push('кнопка ввода API-ключа снова видна всем');
if (bad.length) { console.log('НАЙДЕНО:\n- ' + bad.join('\n- ')); process.exit(1); }
console.log('OK: экраны Заработка чисты');
