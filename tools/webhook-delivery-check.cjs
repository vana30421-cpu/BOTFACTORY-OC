#!/usr/bin/env node
/*
 * webhook-delivery-check.cjs
 * Проверяет, что вебхуки ботов BotFACTORY принимают и message, и callback_query.
 * Причина появления: 19.12.2026 у бота #28 стояло allowed_updates=["message"],
 * из-за этого нажатия кнопок не доходили до воркера.
 *
 * Использование:
 *   node tools/webhook-delivery-check.cjs <token1> [token2 ...]
 *   cat tokens.txt | node tools/webhook-delivery-check.cjs
 *
 * Exit code: 0 — все ок, 1 — есть отклонения.
 */
const https = require('https');

const REQUIRED = ['message', 'callback_query'];

function api(token, method) {
  return new Promise((resolve) => {
    const req = https.request(
      { hostname: 'api.telegram.org', path: `/bot${token}/${method}`, method: 'GET', timeout: 15000 },
      (res) => {
        let data = '';
        res.on('data', (c) => (data += c));
        res.on('end', () => {
          try {
            resolve(JSON.parse(data));
          } catch (e) {
            resolve({ ok: false, description: 'bad json' });
          }
        });
      }
    );
    req.on('error', (e) => resolve({ ok: false, description: e.message }));
    req.on('timeout', () => {
      req.destroy();
      resolve({ ok: false, description: 'timeout' });
    });
    req.end();
  });
}

async function checkToken(token) {
  const me = await api(token, 'getMe');
  const name = me.ok ? '@' + me.result.username : 'unknown';
  const info = await api(token, 'getWebhookInfo');
  if (!info.ok) {
    return { name, ok: false, reason: 'getWebhookInfo: ' + (info.description || 'error') };
  }
  const r = info.result;
  const allowed = Array.isArray(r.allowed_updates) ? r.allowed_updates : [];
  const missing = allowed.length === 0 ? [] : REQUIRED.filter((t) => !allowed.includes(t));
  const ok = missing.length === 0 && r.url && !r.last_error_message;
  return {
    name,
    ok,
    url: r.url || '',
    allowed: allowed.length === 0 ? 'all' : allowed.join(','),
    pending: r.pending_update_count || 0,
    last_error: r.last_error_message || '',
    missing: missing.join(',') || '-',
  };
}

(async () => {
  let tokens = process.argv.slice(2);
  if (tokens.length === 0 && !process.stdin.isTTY) {
    const chunks = [];
    for await (const c of process.stdin) chunks.push(c);
    tokens = Buffer.concat(chunks).toString('utf8').split(/\s+/).filter(Boolean);
  }
  if (tokens.length === 0) {
    console.log('usage: node tools/webhook-delivery-check.cjs <botToken> [moreTokens...]');
    process.exit(2);
  }

  const rows = [];
  for (const t of tokens) rows.push(await checkToken(t));

  console.log('bot | allowed_updates | pending | missing | last_error | ok');
  let bad = 0;
  for (const r of rows) {
    if (!r.ok) bad++;
    console.log(
      [r.name, r.allowed, r.pending, r.missing || '-', r.last_error || '-', r.ok ? 'yes' : 'NO'].join(' | ')
    );
    if (r.ok === false && r.reason) console.log('  reason: ' + r.reason);
  }
  console.log(`\nпроверено ${rows.length}, отклонений ${bad}`);
  process.exit(bad ? 1 : 0);
})();
