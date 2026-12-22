#!/usr/bin/env node
// Офлайн-проверка синка провайдеров: запускает __bfPiarFlowSync и __bfTrafslySync
// из creatorbot_topup_fixed.js с подменённым fetch и in-memory базой D1.
const fs = require('fs');
const path = require('path');
const src = fs.readFileSync(path.resolve(__dirname, '../../bf-deploy/creatorbot_topup_fixed.js'), 'utf8');

function extract(name) {
  const start = src.indexOf('async function ' + name + '(');
  if (start === -1) throw new Error('не найдена функция ' + name);
  let i = src.indexOf('{', start), depth = 0;
  for (let j = i; j < src.length; j++) {
    if (src[j] === '{') depth++;
    else if (src[j] === '}') { depth--; if (depth === 0) return src.slice(start, j + 1); }
  }
  throw new Error('не закрыта функция ' + name);
}

const rows = [];
const fakeDb = {
  prepare(sql) {
    return {
      bind(...args) { this.args = args; return this; },
      async run() { rows.push({ sql, args: this.args || [] }); return { success: true }; }
    };
  }
};

const fakes = {
  fetch: async (url, opts) => {
    if (url.includes('piarflow.com/v1/sponsors')) {
      return { ok: true, json: async () => ({ sponsors: [{ link: 'https://t.me/pf_one', price: 1.5, title: 'PF канал' }] }) };
    }
    if (url.includes('trafsly.com/api/v1/get-sponsors')) {
      return { ok: true, json: async () => ({ status: 'ok', sponsors: [{ ads_id: 777, link: 'https://t.me/tf_one', price: 2, title: 'TF канал' }] }) };
    }
    throw new Error('неожиданный url ' + url);
  },
  AbortController: global.AbortController
};

(async () => {
  const pf = eval('(' + extract('__bfPiarFlowSync') + ')');
  const tf = eval('(' + extract('__bfTrafslySync') + ')');
  const run = async (fn, ...args) => {
    const prev = global.fetch;
    global.fetch = fakes.fetch;
    try { return await fn(...args); } finally { global.fetch = prev; }
  };
  const r1 = await run(pf, fakeDb, 'test-key', '6824942826', '6824942826', { username: 'egor' });
  const r2 = await run(tf, fakeDb, 'test-token', '6824942826', '6824942826');
  const bad = [];
  if (!r1 || r1.ok !== true || r1.count !== 1) bad.push('PiarFlow: ' + JSON.stringify(r1));
  if (!r2 || r2.ok !== true || r2.count !== 1) bad.push('Trafsly: ' + JSON.stringify(r2));
  const pfRow = rows.find(r => String(r.args[0]).startsWith('pf_'));
  const tfRow = rows.find(r => String(r.args[0]).startsWith('tf_'));
  if (!pfRow) bad.push('не записана задача pf_');
  else {
    if (pfRow.args[1] !== 'PiarFlow') bad.push('pf_ провайдер: ' + pfRow.args[1]);
    if (pfRow.args[2] !== 'sub') bad.push('pf_ категория: ' + pfRow.args[2]);
    if (pfRow.args[5] !== 150) bad.push('pf_ награда: ' + pfRow.args[5]);
    if (!String(pfRow.args[9]).includes('https://t.me/pf_one')) bad.push('pf_ ссылка не в meta');
  }
  if (!tfRow) bad.push('не записана задача tf_');
  else {
    if (tfRow.args[0] !== 'tf_777') bad.push('tf_ id: ' + tfRow.args[0]);
    if (tfRow.args[1] !== 'Trafsly') bad.push('tf_ провайдер: ' + tfRow.args[1]);
    if (tfRow.args[5] !== 200) bad.push('tf_ награда: ' + tfRow.args[5]);
    if (!String(tfRow.args[9]).includes('"ads_id":777')) bad.push('tf_ ads_id не в meta');
  }
  const noKey1 = await pf(fakeDb, '', '1', '1', null);
  const noKey2 = await tf(fakeDb, '', '1', '1');
  if (!noKey1 || noKey1.ok !== false) bad.push('PiarFlow без ключа должен вернуть ok:false');
  if (!noKey2 || noKey2.ok !== false) bad.push('Trafsly без ключа должен вернуть ok:false');
  if (bad.length) { console.log('SYNC FAIL:\n- ' + bad.join('\n- ')); process.exit(1); }
  console.log('PROVIDER SYNC: OK (PiarFlow 1 задача, Trafsly 1 задача, без ключей ok:false)');
})();
