#!/usr/bin/env node
// CEO-гейт: одна команда проверяет всё, что должно быть зелёным перед отчётом.
// Тянет свежий main репозитория botfactory и гоняет тесты creator2 + selfcheck staging.
const { execSync } = require('child_process');
const path = require('path');
const repo = '/mnt/archil/buffy/work/botfactory_push';
const run = (cmd, cwd) => {
  try {
    const out = execSync(cmd, { cwd: cwd || repo, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
    return { ok: true, out: out.trim().split('\n').slice(-1)[0] };
  } catch (e) {
    return { ok: false, out: ((e.stdout || '') + (e.stderr || '')).trim().split('\n').slice(-3).join(' | ') };
  }
};

const steps = [];
steps.push(['git pull main', run('git fetch origin main -q && git reset --hard origin/main -q && git log --oneline -1')]);
for (const t of ['ui', 'empty-data', 'live-press', 'full-walk', 'wallet-edge']) {
  steps.push([`tests/${t}`, run(`node tests/creator2/${t}.test.cjs`)]);
}
steps.push(['selfcheck staging', run('node ' + path.join(__dirname, 'endpoint-check.cjs'), __dirname)]);

let bad = 0;
for (const [name, r] of steps) {
  if (!r.ok) bad++;
  console.log(`${r.ok ? 'PASS' : 'FAIL'}  ${name}  ${r.out}`);
}
console.log(`\nCEO-гейт: ${steps.length - bad}/${steps.length} PASS`);
process.exit(bad ? 1 : 0);
