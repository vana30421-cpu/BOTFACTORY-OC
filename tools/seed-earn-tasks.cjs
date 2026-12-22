#!/usr/bin/env node
// Сиды для staging: кладёт проверочные задания в каталог «Заработка», чтобы живьём проверить
// фильтр по провайдеру (Подписки/Просмотры → кнопка PiarFlow и т.д.).
// usage: node tools/seed-earn-tasks.cjs [--clean]
const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '../../bf-deploy');
const clean = process.argv.includes('--clean');
const DB = 'botfactory-test-db';

function d1(sql) {
  const out = execSync(
    `npx --yes wrangler@3 d1 execute ${DB} --remote --json --command ${JSON.stringify(sql)}`,
    { cwd: root, stdio: ['ignore', 'pipe', 'pipe'], maxBuffer: 20 * 1024 * 1024 }
  ).toString();
  const first = out.indexOf('[');
  const json = JSON.parse(out.slice(first));
  return json[0] && json[0].results ? json[0].results : [];
}

function env() {
  const p = path.resolve(root, '../secrets/cloudflare.env');
  for (const line of fs.readFileSync(p, 'utf8').split('\n')) {
    const m = line.match(/^\s*(?:export\s+)?([A-Z0-9_]+)=(.*)$/);
    if (m) process.env[m[1]] = m[2].replace(/^["']|["']$/g, '');
  }
}
env();

if (clean) {
  d1("DELETE FROM creator_earn_tasks WHERE id LIKE 'seed_%'");
  console.log('ушли сиды: удалены');
  process.exit(0);
}

const now = Date.now();
const rows = [
  ['seed_piarflow_1', 'PiarFlow', 'sub', 'Проверка: подписка на канал PiarFlow', 1500],
  ['seed_piarflow_2', 'PiarFlow', 'sub', 'Проверка: подписка на второй канал PiarFlow', 2000],
  ['seed_trafsly_1', 'Trafsly', 'sub', 'Проверка: подписка на канал Trafsly', 1200],
  ['seed_mgram_view_1', 'MGRAM', 'views', 'Проверка: просмотр поста MGRAM', 300]
];

for (const r of rows) {
  d1(
    "INSERT INTO creator_earn_tasks (id, provider, category, title, url, reward_minor, currency, status, created_at, meta) " +
    `VALUES ('${r[0]}', '${r[1]}', '${r[2]}', '${r[3]}', '', ${r[4]}, 'RUB', 'active', ${now}, '{"seed":true}') ` +
    "ON CONFLICT(id) DO UPDATE SET status='active', created_at=" + now
  );
}

const check = d1("SELECT provider, category, COUNT(*) c FROM creator_earn_tasks WHERE status='active' GROUP BY provider, category");
console.log('активные задания в staging:', JSON.stringify(check));
