#!/usr/bin/env node
// Проверка, что /mini отдаёт синтаксически валидный скрипт.
// Использование: node tools/check-mini-script.cjs [url]
const { execFileSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const url = process.argv[2] || 'https://creatorbot-test.vana30421.workers.dev/mini';
(async () => {
  const res = await fetch(url);
  const html = await res.text();
  const scripts = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]).filter(Boolean);
  if (!scripts.length) { console.log('ALERT: no inline script on ' + url); process.exit(1); }
  const tmp = path.join(os.tmpdir(), 'mini-check-' + Date.now() + '.js');
  fs.writeFileSync(tmp, scripts.join('\n'));
  try {
    execFileSync(process.execPath, ['--check', tmp], { stdio: 'pipe' });
    console.log('OK: ' + url + ' script parses (' + scripts.join('').length + ' chars)');
  } catch (e) {
    console.log('ALERT: ' + url + ' script syntax error');
    console.log(String(e.stderr || e.message).split('\n').slice(0, 6).join('\n'));
    process.exitCode = 1;
  } finally {
    try { fs.unlinkSync(tmp); } catch (_e) {}
  }
})();
