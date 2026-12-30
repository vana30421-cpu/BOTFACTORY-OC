// Живая проверка кнопок @TestCreatorBotf_bot в Telegram Web из GitHub Actions (пакет экранов).
// Запуск: node tools/tg_web_check.cjs <state.json> [цели через запятую]
// Цель: "Раздел" (проверить само меню раздела) или "Раздел:Экран" (зайти в раздел и нажать кнопку экрана).
// Печатает JSON: {ok, checks:[{label, after, ok}], error, debug}.
const fs = require('fs');
const { chromium } = require('playwright');

(async () => {
  const statePath = process.argv[2];
  const labels = (process.argv[3] || '').split(',').map(s => s.trim()).filter(Boolean);
  const out = { ok: false, checks: [], error: '', debug: [] };
  let browser;
  try {
    const state = JSON.parse(fs.readFileSync(statePath, 'utf8'));
    browser = await chromium.launch({ args: ['--no-sandbox'] });
    const ctx = await browser.newContext({ storageState: state, viewport: { width: 1280, height: 900 } });
    const page = await ctx.newPage();
    page.setDefaultTimeout(15000);
    await page.goto('https://web.telegram.org/k/#@TestCreatorBotf_bot', { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.evaluate(() => {
      const b = [...document.querySelectorAll('button, .btn-primary, .popup button')]
        .find(x => /^(later|позже|not now|не сейчас)$/i.test((x.innerText || '').trim()));
      if (b) b.click();
    }).catch(() => {});
    const hasBubbles = async () => !!(await page.$('.bubble'));
    try { await page.waitForSelector('.bubble', { timeout: 20000 }); } catch (e) {}
    if (!(await hasBubbles())) {
      await page.reload({ waitUntil: 'domcontentloaded' }).catch(() => {});
      try { await page.waitForSelector('.bubble', { timeout: 20000 }); } catch (e) {}
    }
    if (!(await hasBubbles())) {
      const r = await page.evaluate(() => ({
        url: location.href,
        text: document.body.innerText.slice(0, 150).replace(/\n/g, ' '),
      }));
      throw new Error('чат не открылся: ' + JSON.stringify(r));
    }
    // ждём поле ввода (значит открыт именно чат)
    try { await page.waitForSelector('.input-message-input', { timeout: 15000 }); } catch (e) {}

    const read = async () => page.evaluate(() => {
      const b = [...document.querySelectorAll('.bubble')];
      const last = b[b.length - 1];
      return {
        n: b.length,
        screen: last ? last.innerText.slice(0, 800) : '',
        buttons: last ? [...last.querySelectorAll('.reply-markup button')].map(x => x.innerText.trim()) : [],
      };
    });
    const sig = (r) => (r.screen || '').slice(0, 400) + '|' + (r.buttons || []).length;
    const waitChange = async (prev, ms) => {
      const p0 = sig(prev);
      const t0 = Date.now();
      let r = await read();
      while (Date.now() - t0 < ms) {
        if (sig(r) !== p0) break;
        await page.waitForTimeout(500);
        r = await read();
      }
      await page.waitForTimeout(1200);
      return await read();
    };
    const type = async (text) => {
      const input = page.locator('.input-message-input').first();
      let focused = false;
      try { await input.click({ timeout: 5000 }); focused = true; } catch (e) {}
      if (!focused) {
        // поле ввода может быть скрыто: пробуем кликнуть по низу чата
        await page.mouse.click(760, 850);
        await page.waitForTimeout(500);
      }
      await page.keyboard.type(text, { delay: 35 });
      await page.keyboard.press('Enter');
      return focused;
    };
    const start = async () => {
      for (let attempt = 0; attempt < 2; attempt++) {
        const before = await read();
        const foc = await type('/start');
        const r = await waitChange(before, 14000);
        if (sig(r) !== sig(before) && r.screen) { out.debug.push('start ok n=' + r.n + ' foc=' + foc); return r; }
        out.debug.push('start try' + attempt + ' n0=' + before.n + ' n1=' + r.n + ' foc=' + foc);
        await page.waitForTimeout(1500);
      }
      return await read();
    };
    const click = async (t) => {
      const before = await read();
      const res = await page.evaluate(async (tt) => {
        const btns = [...document.querySelectorAll('.bubble .reply-markup button')].slice(-15);
        const el = btns.filter(b => b.innerText.trim() === tt).pop() || btns.filter(b => b.innerText.includes(tt)).pop();
        if (!el) return { found: false };
        el.scrollIntoView({ block: 'center' });
        await new Promise(r => setTimeout(r, 400));
        const r = el.getBoundingClientRect();
        el.click();
        return { found: true, x: r.x + r.width / 2, y: r.y + r.height / 2 };
      }, t);
      if (!res.found) { out.debug.push('click not found: ' + t); return null; }
      let r = await waitChange(before, 9000);
      if (sig(r) === sig(before)) {
        // повтор настоящей мышью по координатам кнопки
        await page.mouse.click(res.x, res.y);
        r = await waitChange(before, 11000);
      }
      out.debug.push('click ' + t + ' n ' + before.n + '->' + r.n + ' changed=' + (sig(r) !== sig(before)));
      if (sig(r) === sig(before)) return null;
      return r;
    };

    const queue = labels.length ? labels.slice() : ['Заработок'];
    if (queue[0] === '__crawl') {
      // обход бота: главное меню → раздел → кнопки раздела. Пишем карту экранов.
      const m0 = await start();
      const map = {};
      for (const section of (m0.buttons || [])) {
        const s1 = await click(section);
        map[section] = s1 ? { screen: (s1.screen || '').slice(0, 200), buttons: s1.buttons || [] } : null;
      }
      out.map = map;
      out.ok = Object.keys(map).length > 0;
      out.checks.push({ label: '__crawl', after: Object.keys(map).join(', ').slice(0, 300), ok: out.ok });
      if (!out.ok) throw new Error('карта экранов пустая');
      console.log(JSON.stringify(out));
      process.exit(0);
    }
    for (const target of queue) {
      const [section, sub] = target.split(':').map(s => s.trim());
      const m = await start();
      if (!m.screen) { out.checks.push({ label: target, after: '', ok: false, error: 'экран не прочитан' }); continue; }
      const s1 = await click(section);
      if (!s1 || !s1.screen || s1.screen === m.screen) {
        out.checks.push({ label: target, after: '', ok: false, error: 'раздел не открылся', buttons: m.buttons });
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
