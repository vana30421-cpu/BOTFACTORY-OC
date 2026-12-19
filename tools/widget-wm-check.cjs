#!/usr/bin/env node
// Проверка виджета staging: размер PNG и подпись водяных знаков в коде.
const BASE = process.env.STAGING_BASE || "https://creatorbot-test.vana30421.workers.dev";
(async () => {
  const r = await fetch(`${BASE}/widget/28.png`);
  const buf = Buffer.from(await r.arrayBuffer());
  const okSize = buf.length > 5000;
  const isPng = buf.slice(0, 8).toString("hex") === "89504e470d0a1a0a";
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  const src = require("fs").readFileSync(__dirname + "/../creatorbot_topup_fixed.js", "utf8");
  const wm = /drawText\("FORNAVE"/.test(src) && /drawText\("BOTFACTORY"/.test(src);
  const ok = r.status === 200 && isPng && okSize && w === 840 && h === 520 && wm;
  console.log(JSON.stringify({ status: r.status, bytes: buf.length, w, h, watermark: wm, ok }));
  process.exit(ok ? 0 : 1);
})();
