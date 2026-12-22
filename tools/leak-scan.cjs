#!/usr/bin/env node
// Скан утечек в чат: технические тексты ошибок и секреты не должны уходить пользователю.
const fs = require('node:fs');
const path = require('node:path');
const SRC = process.env.BF_SRC || path.join(__dirname, '..', '..', 'bf-deploy', 'creatorbot_topup_fixed.js');
const src = fs.readFileSync(SRC, 'utf8');
const rules = [
  [/sendMsg\(chatId, "[^"]*" \+ \(?\s*e(\.message)?\b/, 'сырой текст ошибки в sendMsg'],
  [/e\.message\s*\+\s*"<\/code>/, 'сообщение ошибки в code-блоке'],
  [/JSON\.stringify\(e\b[^)]*\)\s*\+\s*"[^"]*\\n/, 'stack ошибки в сообщении'],
  [/(API_KEY|BOT_TOKEN|WEBHOOK_SECRET)[^,\n]{0,40}\+\s*(env|token)/, 'возможная утечка секрета в текст'],
];
let hits = 0;
for (const [re, name] of rules) {
  const m = src.match(re);
  if (m) { hits++; console.log('LEAK ' + name + ': ' + m[0].slice(0, 120)); }
}
console.log(`LEAKS total=${hits}`);
process.exit(hits ? 1 : 0);
