#!/usr/bin/env node
// Собирает отчёт по подпискам из telegram/*.json в формате для @helperkkk01bot.
// Запуск: node tools/subs-report.cjs <botfactory_subs.json> <botfactory_log.json>
const fs = require('fs');
const [subsPath, logPath, ledgerPathArg] = process.argv.slice(2);
const ledgerPath = ledgerPathArg || require('path').join(__dirname, '..', '..', 'telegram', 'earnings_ledger.json');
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

// Заработок за сегодня (МСК) в рублях из earnings_ledger.json
let moneyLines = [];
try {
  const L = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
  const day = new Date().toLocaleDateString('ru-RU', { timeZone: 'Europe/Moscow' });
  const today = (L.history || []).filter(h => h && h.at && new Date(h.at).toLocaleDateString('ru-RU', { timeZone: 'Europe/Moscow' }) === day);
  const sum = today.reduce((a, h) => a + Number(h.earned_rub || 0), 0);
  const byAcc = {};
  for (const h of today) byAcc[h.account] = (byAcc[h.account] || 0) + Number(h.earned_rub || 0);
  moneyLines.push('', `💰 Заработано за сегодня: ${sum.toFixed(2)} ₽`);
  for (const [id, name] of Object.entries(accs)) moneyLines.push(`• ${name}: ${(byAcc[id] || 0).toFixed(2)} ₽`);
  if (!today.length) moneyLines.push('(за сегодня сессий с заработком ещё не было)');
} catch (e) { moneyLines.push('', '💰 Заработано за сегодня: нет данных'); }
lines.push(...moneyLines);

const bad = d.subs.filter(s => s.status === 'error');
if (bad.length) lines.push('', 'Не удалось: ' + bad.map(s => `${s.channel} — ${s.note || 'ошибка'}`).join(', '));
console.log(lines.join('\n'));
