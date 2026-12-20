#!/usr/bin/env node
/**
 * Проверка целостности баз BotFACTORY (D1).
 * Сравнивает ключевые счётчики с эталоном и печатает ALERT, если данные просели.
 *
 * Запуск: node tools/db-integrity.cjs [--update]
 *   --update  перезаписать эталон текущими значениями (только после ручной проверки)
 *
 * Коды выхода: 0 — всё в норме, 2 — ALERT (просели данные или ошибка запроса).
 */
const fs = require('fs');
const path = require('path');

const WORK = process.env.BUFFY_WORK || '/mnt/archil/buffy/work';
const STATE = path.join(WORK, 'state', 'db-integrity.json');
const SECRETS = path.join(WORK, 'secrets', 'cloudflare.env');

function loadEnv(file) {
  const out = {};
  for (const line of fs.readFileSync(file, 'utf8').split('\n')) {
    const m = line.match(/^([A-Z0-9_]+)=(.*)$/);
    if (m) out[m[1]] = m[2].trim();
  }
  return out;
}

const env = loadEnv(SECRETS);
const ACC = env.CLOUDFLARE_ACCOUNT_ID;
const TOK = env.CLOUDFLARE_API_TOKEN;

const DBS = [
  { name: 'botdata (прод @BotFactory_Creator_Bot)', id: '9918b7a9-f41a-4b25-b4ba-f47768e9d867' },
  { name: 'botfactory-test-db (staging)', id: '8b4de76d-ec1b-4ec5-a953-9bf79a2cbe41' },
];

const CHECKS = [
  { key: 'creators', sql: 'SELECT COUNT(*) c FROM creators', minDropPct: 0.5, minDropAbs: 3 },
  { key: 'accounts', sql: 'SELECT COUNT(*) c FROM accounts', minDropPct: 0.5, minDropAbs: 2 },
  { key: 'managed_bots', sql: 'SELECT COUNT(*) c FROM managed_bots', minDropPct: 0, minDropAbs: 1 },
  { key: 'bots_with_config', sql: "SELECT COUNT(*) c FROM managed_bots WHERE config IS NOT NULL AND config NOT IN ('', '{}')", minDropPct: 0, minDropAbs: 1 },
];

async function d1(dbId, sql) {
  const res = await fetch(`https://api.cloudflare.com/client/v4/accounts/${ACC}/d1/database/${dbId}/query`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${TOK}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ sql }),
  });
  const j = await res.json();
  if (!j.success) throw new Error(JSON.stringify(j.errors || j).slice(0, 200));
  return j.result[0].results;
}

(async () => {
  const update = process.argv.includes('--update');
  const now = new Date().toISOString();
  let base = {};
  try { base = JSON.parse(fs.readFileSync(STATE, 'utf8')); } catch (e) { base = {}; }
  const next = { ...base };
  const alerts = [];
  for (const db of DBS) {
    next[db.id] = next[db.id] || {};
    for (const ch of CHECKS) {
      let cur;
      try {
        cur = (await d1(db.id, ch.sql))[0].c;
      } catch (e) {
        alerts.push(`${db.name}: ошибка запроса ${ch.key} — ${e.message}`);
        continue;
      }
      const prev = base[db.id] ? base[db.id][ch.key] : undefined;
      if (typeof prev === 'number' && !update) {
        const drop = prev - cur;
        const pct = prev > 0 ? (drop / prev) * 100 : 0;
        if (drop > 0 && (drop >= ch.minDropAbs || pct >= ch.minDropPct)) {
          alerts.push(`${db.name}: ${ch.key} упал с ${prev} до ${cur} (−${drop})`);
        }
      }
      next[db.id][ch.key] = Math.max(cur, update ? cur : (typeof prev === 'number' && cur < prev ? prev : cur));
      console.log(`${db.name}  ${ch.key}: ${cur}${typeof prev === 'number' ? ` (эталон ${prev})` : ''}`);
    }
  }
  next.updatedAt = now;
  fs.mkdirSync(path.dirname(STATE), { recursive: true });
  fs.writeFileSync(STATE, JSON.stringify(next, null, 2));
  if (alerts.length) {
    console.log('ALERT');
    for (const a of alerts) console.log(' - ' + a);
    process.exit(2);
  }
  console.log('OK');
})().catch((e) => { console.log('ALERT'); console.log(' - ' + e.message); process.exit(2); });
