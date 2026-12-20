#!/usr/bin/env node
// Проверяет ai/agents/<dept>/PROMPT.md у всех 20 департаментов: файл на месте и есть 7 пунктов.
// Запуск: node tools/check-prompts.cjs (код выхода 1, если есть проблемы).
const fs = require('fs');
const path = require('path');

const departments = [
  'marketing', 'sales', 'research', 'strategy', 'executive', 'investor-relations',
  'product', 'dev', 'design', 'engineering', 'ai-engineering', 'qa', 'security',
  'devops', 'documentation', 'customer-success', 'hr', 'legal', 'post-launch', 'ops'
];

const checks = [
  ['Роль', /роль/i],
  ['Задача', /задача/i],
  ['Что включить', /что включ/i],
  ['Формат', /формат/i],
  ['Стиль', /стиль/i],
  ['Уточняющие вопросы', /уточня/i],
  ['Пример', /пример/i]
];

const problems = [];
let ok = 0;

for (const dept of departments) {
  const file = path.join('ai', 'agents', dept, 'PROMPT.md');
  if (!fs.existsSync(file)) {
    problems.push(`${dept}: нет PROMPT.md`);
    continue;
  }
  const text = fs.readFileSync(file, 'utf8');
  const lines = text.split(/\r?\n/).filter((l) => /^\d+\.\s/.test(l));
  const missing = checks.filter(([, re]) => !lines.some((l) => re.test(l))).map(([name]) => name);
  if (missing.length || lines.length < 7) {
    problems.push(`${dept}: ${missing.length ? 'нет ' + missing.join(', ') : ''}${lines.length < 7 ? ' (пунктов ' + lines.length + ')' : ''}`.trim());
  } else {
    ok++;
  }
}

if (problems.length) {
  console.log(problems.join('\n'));
  process.exit(1);
}
console.log(`OK: ${ok}/${departments.length}`);
