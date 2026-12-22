#!/usr/bin/env node
// Тренд заглушек в Creator: считает заглушки и дописывает точку в журнал.
// Запуск: node tools/stub-trend.cjs
const { execSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const out = execSync('node tools/scan-placeholders.cjs', { encoding: 'utf8', cwd: path.join(__dirname, '..') });
const m = out.match(/итого заглушек:\s*(\d+)/);
const total = m ? Number(m[1]) : null;
const f = path.join(__dirname, '..', 'ai/memory/growth/stub-trend.json');
let hist = [];
try { hist = JSON.parse(fs.readFileSync(f, 'utf8')); } catch (_e) { hist = []; }
const prev = hist.length ? hist[hist.length - 1].total : null;
const now = new Date().toISOString().slice(0, 16) + 'Z';
hist.push({ ts: now, total, delta: prev === null ? null : total - prev });
fs.writeFileSync(f, JSON.stringify(hist.slice(-200), null, 1));
console.log(`stubs total=${total} prev=${prev} delta=${prev === null ? 'n/a' : total - prev}`);
