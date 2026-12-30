// Живая проверка кнопок @TestCreatorBotf_bot в Telegram Web из GitHub Actions (пакет экранов).
// Запуск: node tools/tg_web_check.cjs <state.json> [цели через запятую]
// Цель: "Раздел" (проверить само меню раздела) или "Раздел:Экран" (зайти в раздел и нажать кнопку экрана).
// Печатает JSON: {ok, checks:[{label, after, ok}], error}.
const fs = require('fs');
const { chromium } = require('playwright');

(async () => {
  const statePath = process.argv[2];
  const labels = (process.argv[3] || '').split(',').map(s => s.trim()).filter(Boolean);
  const out = { ok: false, checks: [], error: '' };
  let browser;
  try {
    const state = JSON.parse(fs.readFileSync(statePath, 'utf8'));
    browser = await chromium.launch({ args: ['--no-sandbox'] });
    const ctx = await browser.newContext({ storageState: state, viewport: { width: 1280, height: 900 } });
    const page = await ctx.newPage();
    await page.goto('https://web.telegram.org/k/#@TestCreatorBotf_bot', { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.keyboard.press('Escape').catch(() => {});
    await page.evaluate(() => {
      const b = [...document.querySelectorAll('button, .btn-primary, .popup button')]
        .find(x => /^(later|позже|not now|не сейчас)$/i.test((x.innerText || '').trim()));
      if (b) b.click();
    }).catch(() => {});
    await page.waitForTimeout(1500);
    try {
      await page.waitForSelector('.bubble', { timeout: 15000 });
    } catch (e) {
      await page.reload({ waitUntil: 'domcontentloaded' }).catch(() => {});
      await page.waitForTimeout(8000);
      try { await page.waitForSelector('.bubble', { timeout: 15000 }); } catch (e2) {}
    }
    if (!(await page.$('.bubble'))) {
      const r = await page.evaluate(() => ({
        url: location.href,
        login: !!document.querySelector('.auth-form, #auth-pages'),
        text: document.body.innerText.slice(0, 120).replace(/\n/g, ' '),
      }));
      throw new Error('чат не открылся: ' + JSON.stringify(r));
    }
    const read = async () => page.evaluate(() => {
      const b = [...document.querySelectorAll('.bubble')];
      const last = b[b.length - 1];
      return {
        screen: last ? last.innerText.slice(0, 800) : '',
        buttons: last ? [...last.querySelectorAll('.reply-markup button')].map(x => x.innerText.trim()) : [],
      };
    });
    const count = async () => page.evaluate(() => document.querySelectorAll('.bubble').length);
    const type = async (text) => {
      await page.keyboard.press('Escape').catch(() => {});
      const input = page.locator('.input-message-input').first();
      try { await input.click({ timeout: 4000 }); }
      catch (e) { await page.mouse.click(700, 760); }
      await page.keyboard.type(text, { delay: 30 });
      await page.keyboard.press('Enter');
    };
    const waitReply = async (ms) => {
      try {
        await page.waitForFunction(() => {
          const b = [...document.querySelectorAll('.bubble')];
          const l = b[b.length - 1];
          return !!(l && l.querySelectorAll('.reply-markup button').length);
        }, null, { timeout: ms });
      } catch (e) {}
      return read();
    };
    const start = async () => {
      for (let attempt = 0; attempt < 2; attempt++) {
        const before = await count();
        try { await type('/start'); } catch (e) {}
        await page.waitForTimeout(2500);
        if (await count() > before) { const r = await waitReply(12000); if (r.buttons.length) return r; }
      }
      return await waitReply(8000);
    };
    const click = async (t) => {
      const pos = await page.evaluate((tt) => {
        const btns = [...document.querySelectorAll('.bubble .reply-markup button')].slice(-12);
        const el = btns.filter(b => b.innerText.trim() === tt).pop() || btns.filter(b => b.innerText.includes(tt)).pop();
        if (!el) return null;
        el.scrollIntoView({ block: 'center' });
        const r = el.getBoundingClientRect();
        return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
      }, t);
      if (!pos) return null;
      await page.mouse.click(pos.x, pos.y);
      await page.waitForTimeout(2500);
      await waitReply(12000);
      return read();
    };
    const queue = labels.length ? labels.slice() : ['Заработок'];
    for (const target of queue) {
      const [section, sub] = target.split(':').map(s => s.trim());
      const m = await start();
      if (!m.screen) { out.checks.push({ label: target, after: '', ok: false, error: 'экран не прочитан' }); continue; }
      const s1 = await click(section);
      if (!s1 || !s1.screen || s1.screen === m.screen) {
        out.checks.push({ label: target, after: '', ok: false, error: 'раздел не открылся' });
        continue;
      }
      if (!sub) {
        out.checks.push({ label: target, after: s1.screen.slice(0, 300), buttons: s1.buttons, ok: true });
        continue;
      }
      const s2 = await click(sub);
      const ok = !!(s2 && s2.screen && s2.screen !== s1.screen);
      out.checks.push({ label: target, after: (s2 ? s2.screen : '').slice(0, 300), buttons: s2 ? s2.buttons : [], sectionButtons: s1.buttons || [], ok, error: ok ? '' : 'экран не открылся' });
    }
    out.ok = out.checks.some(c => c.ok && c.after);
    if (!out.ok) throw new Error('ни один экран не открылся');
  } catch (e) {
    out.error = String(e && e.message || e).slice(0, 300);
  } finally {
    if (browser) await browser.close().catch(() => {});
  }
  console.log(JSON.stringify(out));
  process.exit(out.ok ? 0 : 1);
})();
