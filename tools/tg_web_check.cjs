// Живая проверка кнопок @TestCreatorBotf_bot в Telegram Web из GitHub Actions (пакет экранов).
// Запуск: node tools/tg_web_check.cjs <state.json> [метки кнопок через запятую]
// Печатает JSON: {ok, checks:[{label, screen, buttons, after}], error}.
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
    await page.goto('https://web.telegram.org/k/#@TestCreatorBotf_bot', { waitUntil: 'domcontentloaded', timeout: 45000 });
    await page.waitForSelector('.bubble', { timeout: 30000 });
    const input = await page.$('.input-message-input');
    if (input) {
      await input.click();
      await page.keyboard.type('/start', { delay: 30 });
      await page.keyboard.press('Enter');
      await page.waitForTimeout(4000);
    }
    const read = async () => page.evaluate(() => {
      const b = [...document.querySelectorAll('.bubble')];
      const last = b[b.length - 1];
      return {
        screen: last ? last.innerText.slice(0, 800) : '',
        buttons: last ? [...last.querySelectorAll('.reply-markup button')].map(x => x.innerText.trim()) : [],
      };
    });
    let st = await read();
    if (!st.screen) throw new Error('экран не прочитан');
    const queue = labels.length ? labels.slice() : ['Заработок'];
    for (const target of queue) {
      const pos = await page.evaluate((t) => {
        const btns = [...document.querySelectorAll('.bubble .reply-markup button')];
        const el = btns.filter(b => b.innerText.trim() === t).pop() || btns.filter(b => b.innerText.includes(t)).pop();
        if (!el) return null;
        el.scrollIntoView({ block: 'center' });
        const r = el.getBoundingClientRect();
        return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
      }, target);
      if (!pos) { out.checks.push({ label: target, screen: st.screen.slice(0, 200), after: '', error: 'кнопка не найдена' }); continue; }
      await page.mouse.click(pos.x, pos.y);
      await page.waitForTimeout(4000);
      const after = await read();
      out.checks.push({ label: target, screen: st.screen.slice(0, 200), buttons: st.buttons, after: after.screen.slice(0, 300), afterButtons: after.buttons });
      st = after;
    }
    out.ok = out.checks.some(c => c.after && c.after !== c.screen);
    if (!out.ok) throw new Error('ни один экран не сменился');
  } catch (e) {
    out.error = String(e && e.message || e).slice(0, 300);
  } finally {
    if (browser) await browser.close().catch(() => {});
  }
  console.log(JSON.stringify(out));
  process.exit(out.ok ? 0 : 1);
})();
