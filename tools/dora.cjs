#!/usr/bin/env node
// DORA-метрики за день по реальным файлам: деплои (deploys), коммиты (git), сбои (FAIL в deploys).
const fs = require('node:fs');
const path = require('node:path');
const { execSync } = require('node:child_process');
const day = process.argv[2] || new Date(Date.now() + 3 * 3600 * 1000).toISOString().slice(0, 10);
const root = path.join(__dirname, '..');
const depFile = path.join(root, 'ai', 'memory', 'deploys', `${day}.md`);
let deploys = 0, fails = 0, lines = [];
if (fs.existsSync(depFile)) {
  lines = fs.readFileSync(depFile, 'utf8').split('\n').filter(l => /^- \d\d:\d\d/.test(l));
  deploys = lines.length;
  fails = lines.filter(l => /FAIL/.test(l)).length;
}
let commits = 0;
try {
  const out = execSync(`git -C "${path.join(root, '..', 'bf-deploy')}" log --since="${day} 00:00 +0300" --until="${day} 23:59 +0300" --oneline`, { encoding: 'utf8' });
  commits = out.split('\n').filter(Boolean).length;
} catch (_e) { commits = 0; }
const cfr = deploys ? ((fails / deploys) * 100).toFixed(1) + '%' : 'n/a';
console.log(`DORA ${day}: deploys=${deploys} commits=${commits} change_failure_rate=${cfr}`);
