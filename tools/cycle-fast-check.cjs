#!/usr/bin/env node
// Быстрая проверка состояния Creator за один запуск (цель: <15 секунд).
// Проверяет: staging health, виджет-карточку, аудит callback-кнопок.
const path = require('path');
const { execSync } = require('child_process');
const BASE = process.env.CREATOR_BASE || 'https://creatorbot-test.vana30421.workers.dev';
const checks = [
  ['GET /', ''],
  ['GET /mini', ''],
  ['GET /app', ''],
  ['GET /widget/28.png', ''],
];
(async () => {
  const out = [];
  let fail = 0;
  for (const [label, p] of checks) {
    const url = BASE + p.replace(/^GET /, '');
    try {
      const r = await fetch(url, { method: 'GET' });
      out.push(`${label} -> ${r.status}`);
      if (r.status >= 400) fail++;
    } catch (e) {
      out.push(`${label} -> ERR ${String(e.message || e).slice(0, 60)}`);
      fail++;
    }
  }
  const root = path.resolve(__dirname, '..');
  const fs = require('fs');
  if (fs.existsSync(path.join(root, 'tools/audit-callbacks.cjs')) && fs.existsSync(path.join(root, 'creatorbot_topup_fixed.js'))) {
    try {
      const audit = execSync('node tools/audit-callbacks.cjs', {
        cwd: root, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe']
      });
      out.push('audit: ' + audit.trim().split('\n').pop());
    } catch (e) {
      out.push('audit: ERR ' + String(e.message || e).slice(0, 80));
      fail++;
    }
  } else {
    out.push('audit: skipped (кода Creator в этом репо нет)');
  }
  console.log(out.join('\n'));
  console.log(fail === 0 ? 'OK' : `FAILED: ${fail}`);
  process.exit(fail === 0 ? 0 : 1);
})();
