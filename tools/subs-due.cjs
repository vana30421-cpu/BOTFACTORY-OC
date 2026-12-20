#!/usr/bin/env node
// Показывает, от каких Telegram-каналов пора отписаться (botfactory + imperia).
// Использование: node tools/subs-due.cjs [--root /mnt/archil/buffy/work]
const fs = require('fs');
const path = require('path');
const root = (process.argv.includes('--root') ? process.argv[process.argv.indexOf('--root') + 1] : '/mnt/archil/buffy/work');
const now = new Date();
const files = [
  ['telegram/botfactory_subs.json', 'Exchange_BotFactoryBot'],
  ['telegram/imperia_subs.json', 'imperia_tg_bot'],
];
let due = 0, active = 0;
for (const [rel, via] of files) {
  const p = path.join(root, rel);
  if (!fs.existsSync(p)) continue;
  const data = JSON.parse(fs.readFileSync(p, 'utf8'));
  for (const s of data.subs || []) {
    if (s.status !== 'active') continue;
    active++;
    const t = s.unsub_at ? new Date(s.unsub_at) : null;
    if (t && t <= now) {
      due++;
      console.log(`DUE  ${via}  ${s.channel || s.title}  аккаунт ${s.account_id || '?'}  с ${s.unsub_at}`);
    }
  }
}
console.log(`-- активно ${active}, к отписке ${due}`);
process.exit(0);
