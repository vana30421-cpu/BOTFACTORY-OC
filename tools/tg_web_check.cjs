// Живая проверка кнопок @TestCreatorBotf_bot в Telegram Web из GitHub Actions.
// Сессия берётся из файла storageState (секрет TG_WEB_STATE, base64(gzip(json))).
// Запуск: node tools/tg_web_check.cjs <state.json> [метка кнопки]
// Печатает JSON: {ok, screen, buttons, pressed, after, error}.
const fs = require('fs');
const { chromium } = require('playwright');

(async () => {
  const statePath = process.argv[2];
  const label = process.argv[3] || '';
  const out = { ok: false, screen: '', buttons: [], pressed: '', after: '', error: '' };
  let browser;
  try {
    const state = JSON.parse(fs.readFileSync(statePath, 'utf8'));
    browser = await chromium.launch({ args: ['--no-sandbox'] });
    const ctx = await browser.newContext({ storageState: state, viewport: { width: 1280, height: 900 } });
    const page = await ctx.newPage();
    await page.goto('https://web.telegram.org/k/#@TestCreatorBotf_bot', { waitUntil: 'domcontentloaded', timeout: 45000 });
    await page.waitForSelector('.bubble', { timeout: 30000 });
    // отправляем /start, чтобы получить свежий экран меню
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
        screen: last ? last.innerText.slice(0, 600) : '',
        buttons: last ? [...last.querySelectorAll('.reply-markup button')].map(x => x.innerText.trim()) : [],
      };
    });
    let st = await read();
    out.screen = st.screen;
    out.buttons = st.buttons;
    if (!st.screen) throw new Error('экран не прочитан');
    const target = label || (st.buttons.find(x => /Заработок|Мой кабинет|Продвижение/.test(x)) || st.buttons[0] || '');
    if (!target) throw new Error('кнопок нет');
    const pos = await page.evaluate((t) => {
      const btns = [...document.querySelectorAll('.bubble .reply-markup button')];
      const el = btns.filter(b => b.innerText.trim() === t).pop() || btns.filter(b => b.innerText.includes(t)).pop();
      if (!el) return null;
      el.scrollIntoView({ block: 'center' });
      const r = el.getBoundingClientRect();
      return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
    }, target);
    if (!pos) throw new Error('кнопка не найдена: ' + target);
    await page.mouse.click(pos.x, pos.y);
    await page.waitForTimeout(4000);
    const after = await read();
    out.pressed = target;
    out.after = (after.screen || '').slice(0, 400);
    out.ok = after.screen !== st.screen;
    if (!out.ok) throw new Error('экран не изменился после нажатия');
  } catch (e) {
    out.error = String(e && e.message || e).slice(0, 300);
  } finally {
    if (browser) await browser.close().catch(() => {});
  }
  console.log(JSON.stringify(out));
  process.exit(out.ok ? 0 : 1);
})();
