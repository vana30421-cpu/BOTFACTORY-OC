#!/usr/bin/env node
// Считает реальную скорость по файлам циклов: сколько изменений в продукте за блок.
const fs = require("fs");
const path = require("path");
const day = process.argv[2] || new Date().toISOString().slice(0, 10);
const dir = path.join(__dirname, "..", "ai", "memory", "cycles");
const files = fs.readdirSync(dir).filter((f) => f.startsWith(day)).sort();
let sum = 0;
const rows = [];
for (const f of files) {
  const t = fs.readFileSync(path.join(dir, f), "utf8");
  const m = t.match(/В продукте:\s*(\d+)/);
  const n = m ? Number(m[1]) : 0;
  sum += n;
  rows.push(`${f.slice(11, 16)}  ${n}`);
}
const hours = Math.max(1, files.length / 4);
console.log(rows.join("\n"));
console.log(`\nблоков: ${files.length}, изменений: ${sum}, в час: ${(sum / hours).toFixed(1)}`);
