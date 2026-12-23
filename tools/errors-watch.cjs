#!/usr/bin/env node
// Ошибки Runtime из D1 (таблица errors) за последний час. Код 1, если есть новые.
const { execSync } = require("child_process");
const db = process.argv[2] || "botfactory-test-db";
const cfg = process.argv[3] || "../bf-deploy/wrangler.staging.toml";
const since = Date.now() - 60 * 60 * 1000;
const sql = "SELECT at, where_text, message FROM errors WHERE at > " + since + " ORDER BY at DESC LIMIT 20";
let out = "";
try {
  out = execSync(`npx wrangler d1 execute ${db} --remote -c ${cfg} --command "${sql}" --json`, { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
} catch (e) { console.log("ERRORS_WATCH: запрос не прошёл"); process.exit(2); }
let rows = [];
try { rows = (JSON.parse(out)[0]?.results) || []; } catch (_e) { rows = []; }
if (!rows.length) { console.log("ERRORS_WATCH ok: за час ошибок нет"); process.exit(0); }
rows.forEach(r => console.log(`ERRORS_WATCH ${new Date(r.at).toISOString()} ${r.where_text}: ${String(r.message).split("\n")[0]}`));
process.exit(1);
