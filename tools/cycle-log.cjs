#!/usr/bin/env node
// Единый лог цикла: пишет файл с обязательными полями, чтобы скорость считалась честно.
// Использование: node tools/cycle-log.cjs HHMM <изменений_в_продукте> "что сделано" [тихий|день]
const fs = require('node:fs');
const path = require('node:path');
const [hhmm, product, what, mode] = process.argv.slice(2);
if (!hhmm || product === undefined) {
  console.error('usage: cycle-log.cjs HHMM PRODUCT_COUNT "what" [quiet]');
  process.exit(1);
}
const now = new Date();
// МСК = UTC+3
const msk = new Date(now.getTime() + 3 * 3600 * 1000);
const day = msk.toISOString().slice(0, 10);
const dir = path.join(__dirname, '..', 'ai', 'memory', 'cycles');
fs.mkdirSync(dir, { recursive: true });
const file = path.join(dir, `${day}-${hhmm.padStart(4, '0')}.md`);
const _h = hhmm.padStart(4, '0').slice(0, 2);
const _m = hhmm.padStart(4, '0').slice(2);
const body = `# Цикл ${day} ${_h}:${_m} МСК${mode === 'quiet' ? ' (тихий режим)' : ''}

## Сделано
- ${what || '—'}

В продукте: ${Number(product) || 0}

## Блокеры
- @Exchange_BotFactoryBot: рекламный анлок. @imperia_tg_bot не выполнен.
`;
fs.writeFileSync(file, body);
console.log('written', file);
