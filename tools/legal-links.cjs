#!/usr/bin/env node
// Скан ссылок на документы: заглушки (telegra.ph пустышки, your_*) не должны уходить пользователю.
const fs = require('node:fs');
const path = require('node:path');
const SRC = process.env.BF_SRC || path.join(__dirname, '..', '..', 'bf-deploy', 'creatorbot_topup_fixed.js');
const src = fs.readFileSync(SRC, 'utf8');
const rules = [
  [/t\.me\/your_[a-z_]*/g, 'заглушка t.me/your_*'],
  [/https:\/\/telegra\.ph\/(offer|privacy|user_agreement|personal_data)\b/g, 'пустая telegra.ph-ссылка на документ'],
];
let total = 0;
for (const [re, name] of rules) {
  const m = src.match(re) || [];
  if (m.length) { total += m.length; console.log(`${name}: ${m.length} (${[...new Set(m)].slice(0, 3).join(', ')})`); }
}
console.log(`LEGAL placeholders=${total}`);
process.exit(total ? 1 : 0);
