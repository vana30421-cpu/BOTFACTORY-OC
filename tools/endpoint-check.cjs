#!/usr/bin/env node
// Проверка служебных эндпоинтов staging с обходом кэша CDN (параметр nc).
// Причина: три прогона подряд вернули старый ответ из кэша и стоили лишних циклов.
const fs = require('fs');
const path = require('path');
const BASE = 'https://creatorbot-test.vana30421.workers.dev';
const keyPath = path.join('/mnt/archil/buffy/work/secrets/selfcheck.key');
const key = fs.existsSync(keyPath) ? fs.readFileSync(keyPath, 'utf8').trim() : '';

async function hit(p) {
  const url = `${BASE}${p}?key=${key}&nc=${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
  const r = await fetch(url, { headers: { 'Cache-Control': 'no-cache', Pragma: 'no-cache' } });
  const text = await r.text();
  return { path: p, status: r.status, body: text.slice(0, 500) };
}

(async () => {
  const targets = ['/selfcheck', '/selfcheck/write', '/selfcheck/message-path'];
  for (const t of targets) {
    try {
      const r = await hit(t);
      console.log(`${r.status} ${r.path} ${r.body}`);
    } catch (e) {
      console.log(`ERR ${t} ${e.message}`);
    }
  }
})();
