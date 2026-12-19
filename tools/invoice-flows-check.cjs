#!/usr/bin/env node
// Проверка: все потоки счетов пишут в creator_invoices и показывают номер заявки.
const fs = require("fs");
const src = fs.readFileSync(__dirname + "/../creatorbot_topup_fixed.js", "utf8");
const inserts = (src.match(/INSERT[^;]{0,200}creator_invoices/g) || []).length;
const expiry = /⏳ Счёт на/.test(src) && /оплата по нему не пришла/.test(src);
const search = /#?\$\{?[^\n]{0,20}req|findRequestByNumber|request_number/i.test(src);
const numbers = /global_counters|nextRequestNumber|next_number/.test(src);
const ok = inserts >= 5 && expiry && numbers;
console.log(JSON.stringify({ invoiceInserts: inserts, expiryText: expiry, numbering: numbers, adminSearch: search, ok }));
process.exit(ok ? 0 : 1);
