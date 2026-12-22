#!/usr/bin/env node
// Добавляет итог цикла в память компании и обновляет сводку index.json.
const fs = require("fs"), path = require("path");
const dir = path.join(__dirname, "..", "ai", "memory", "brain");
fs.mkdirSync(dir, { recursive: true });
const text = process.argv.slice(2).join(" ").trim() || "(без описания)";
const now = new Date(Date.now() + 3 * 3600 * 1000).toISOString().slice(0, 16).replace("T", " ");
fs.appendFileSync(path.join(dir, "journal.md"), `\n- ${now} МСК · ${text}\n`);
const sections = ["journal","facts","decisions","promises","mistakes","ideas","retro"];
const counts = {};
for (const s of sections) {
  const f = path.join(dir, s + ".md");
  counts[s] = fs.existsSync(f) ? fs.readFileSync(f, "utf8").split("\n").filter((l) => /^- /.test(l)).length : 0;
}
fs.writeFileSync(path.join(dir, "index.json"), JSON.stringify({ updated: now + " МСК", counts, last: text }, null, 2) + "\n");
console.log("memory updated:", JSON.stringify(counts));
