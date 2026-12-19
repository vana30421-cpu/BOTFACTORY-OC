#!/usr/bin/env node
/*
 * web-login-check.cjs — проверяет, что веб-версия Creator не висит на загрузке без входа.
 * Причина: 19.12.2026 /mini без токена показывал «Загрузка профиля...» бесконечно.
 *
 * Использование:
 *   node tools/web-login-check.cjs [baseUrl]
 * По умолчанию: https://creatorbot-test.vana30421.workers.dev
 * Exit 1, если хотя бы одна проверка провалена.
 */
const BASE = (process.argv[2] || 'https://creatorbot-test.vana30421.workers.dev').replace(/\/+$/, '');

let fail = 0;
function ok(name, cond, extra = '') {
  if (cond) {
    console.log('ok   ' + name);
  } else {
    fail++;
    console.log('FAIL ' + name + (extra ? ' — ' + extra : ''));
  }
}

async function get(path) {
  const res = await fetch(BASE + path, { redirect: 'follow' });
  const body = await res.text();
  return { status: res.status, body };
}

(async () => {
  console.log('base: ' + BASE);

  const mini = await get('/mini');
  ok('/mini 200', mini.status === 200, 'status ' + mini.status);
  ok('/mini показывает экран входа', /Вход в веб-версию Creator/.test(mini.body));
  ok('/mini содержит блок входа', /id="login"/.test(mini.body) && /id="loginBotBtn"/.test(mini.body));
  // Статичный подзаголовок «Загрузка профиля...» в разметке остаётся, но JS меняет его на «Вход не выполнен».
  ok('/mini переключает подзаголовок на «Вход не выполнен»', /Вход не выполнен/.test(mini.body));

  const bad = await get('/mini?web_token=bad_token_check');
  ok('/mini с плохим токеном отвечает', bad.status === 200, 'status ' + bad.status);
  ok('/mini с плохим токеном без 5xx', bad.status < 500);

  for (const apiPath of ['/mini-api/me', '/mini-api/settings']) {
    const r = await get(apiPath);
    ok(apiPath + ' без токена не 5xx', r.status < 500, 'status ' + r.status);
    let json = null;
    try { json = JSON.parse(r.body); } catch (e) {}
    ok(apiPath + ' без токена не отдаёт данные', !json || json.ok !== true);
  }

  console.log(fail ? `\nпровалено ${fail}` : '\nвсе проверки прошли');
  process.exit(fail ? 1 : 0);
})();
