#!/usr/bin/env node
// Собирает отчёт по подпискам из telegram/*.json в формате для @helperkkk01bot.
// Запуск: node tools/subs-report.cjs <botfactory_subs.json> <botfactory_log.json>
const fs = require('fs');
const [subsPath, logPath] = process.argv.slice(2);
if (!subsPath) { console.error('нужен путь к botfactory_subs.json'); process.exit(1); }
const d = JSON.parse(fs.readFileSync(subsPath, 'utf8'));
const now = new Date();
const fmt = s => new Date(s).toLocaleString('ru-RU', { timeZone: 'Europe/Moscow', day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
const accs = { '6824942826': 'Аккаунт 1 (EGOR)', '7530991227': 'Аккаунт 2 (Саня)', '8753050744': 'Аккаунт 3 (Владимир)' };
const lines = ['Отчёт по подпискам:'];
for (const [id, name] of Object.entries(accs)) {
  const act = d.subs.filter(s => s.account_id === id && s.status === 'active');
  lines.push('', `${name}, ${id}:`);
  if (!act.length) lines.push('• подписок 0');
  for (const s of act) lines.push(`• ${s.channel} (${s.title}), до отписки ${fmt(s.unsub_at)}`);
  lines.push(`всего: ${act.length} шт`);
  const due = act.filter(s => new Date(s.unsub_at) <= now);
  lines.push(`к отписке сейчас: ${due.length} шт`);
}
const bad = d.subs.filter(s => s.status === 'error');
if (bad.length) lines.push('', 'Не удалось: ' + bad.map(s => `${s.channel} — ${s.note || 'ошибка'}`).join(', '));
console.log(lines.join('\n'));
