#!/usr/bin/env node
/** Экспорт D1 в SQL-файл: node tools/db-backup.cjs [botdata|staging|all] */
const fs = require('fs');
const path = require('path');
const WORK = process.env.BUFFY_WORK || '/mnt/archil/buffy/work';
const env = {};
for (const line of fs.readFileSync(path.join(WORK, 'secrets', 'cloudflare.env'), 'utf8').split('\n')) {
  const m = line.match(/^([A-Z0-9_]+)=(.*)$/);
  if (m) env[m[1]] = m[2].trim();
}
const ACC = env.CLOUDFLARE_ACCOUNT_ID, TOK = env.CLOUDFLARE_API_TOKEN;
const DBS = { botdata: '9918b7a9-f41a-4b25-b4ba-f47768e9d867', staging: '8b4de76d-ec1b-4ec5-a953-9bf79a2cbe41' };
const which = process.argv[2] || 'botdata';
const names = which === 'all' ? Object.keys(DBS) : [which];

async function api(method, p, body) {
  const r = await fetch(`https://api.cloudflare.com/client/v4/accounts/${ACC}${p}`, {
    method, headers: { Authorization: `Bearer ${TOK}`, 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  });
  return r.json();
}

(async () => {
  const dir = path.join(WORK, 'backups');
  fs.mkdirSync(dir, { recursive: true });
  for (const name of names) {
    const db = DBS[name];
    if (!db) throw new Error('unknown db ' + name);
    let res = (await api('POST', `/d1/database/${db}/export`, { output_format: 'polling' })).result;
    const at = res.at_bookmark;
    for (let i = 0; i < 40 && res.status !== 'complete'; i++) {
      await new Promise((r) => setTimeout(r, 3000));
      res = (await api('POST', `/d1/database/${db}/export`, { output_format: 'polling', current_bookmark: at })).result;
    }
    if (res.status !== 'complete') throw new Error('export timeout ' + name);
    const buf = Buffer.from(await (await fetch(res.result.signed_url)).arrayBuffer());
    const stamp = new Date().toISOString().slice(0, 16).replace(/[:T]/g, '-');
    const file = path.join(dir, `d1-${name}-${stamp}.sql`);
    fs.writeFileSync(file, buf);
    // держим последние 3 бэкапа на базу
    const old = fs.readdirSync(dir).filter((f) => f.startsWith(`d1-${name}-`) && f.endsWith('.sql')).sort();
    for (const f of old.slice(0, Math.max(0, old.length - 3))) fs.unlinkSync(path.join(dir, f));
    console.log(`${name}: ${buf.length} байт -> ${file}`);
  }
})().catch((e) => { console.error('backup failed:', e.message); process.exit(1); });
