#!/usr/bin/env node
// Сводка блока: hash, тесты, время. Использование: node tools/block-report.cjs <hash> [функций]
const { execSync } = require('child_process');
const hash = process.argv[2] || 'HEAD';
const features = Number(process.argv[3] || 0);
const git = (c) => { try { return execSync(c, { encoding: 'utf8' }).trim(); } catch { return ''; } };
const short = git(`git rev-parse --short ${hash}`);
const subject = git(`git log -1 --format=%s ${hash}`);
const when = git(`git log -1 --format=%cd --date=format:'%H:%M' ${hash}`);
console.log(`Блок. Коммит ${short} (${when}): ${subject}`);
console.log(`Функций: ${features}`);
