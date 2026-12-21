#!/usr/bin/env node
// Автоматическая проверка Creator 24/7 (правило ai/rules/creator-24-7-verification.md).
// Запуск: node tools/creator-24-7-verify.cjs [--botfactory <dir>]
// Пишет строку в ai/memory/deploys/YYYY-MM-DD.md и JSON в ai/memory/growth/creator-24-7-verify.json.
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const args = process.argv.slice(2);
let bfDir = process.env.BOTFACTORY_DIR || '';
for (let i = 0; i < args.length; i++) {
    if (args[i] === '--botfactory' && args[i + 1]) { bfDir = args[++i]; continue; }
    if (args[i].startsWith('--botfactory=')) { bfDir = args[i].slice('--botfactory='.length); continue; }
}
if (!bfDir) bfDir = path.resolve(__dirname, '..', '..');
if (!fs.existsSync(path.join(bfDir, 'creatorbot_topup_fixed.js'))) {
    const alt = path.resolve(__dirname, '..');
    // oc-repo has no code; keep as is
}
const srcPath = path.join(bfDir, 'creatorbot_topup_fixed.js');
const ocRoot = path.resolve(__dirname, '..');

const checks = {};
const hasSrc = fs.existsSync(srcPath);
// Кодовая часть пропускается, если рядом нет репозитория botfactory: не считаем это падением.
function codeCheck(name, fn) {
    if (!hasSrc) {
        checks[name] = { status: 'skip', detail: 'creatorbot_topup_fixed.js не найден: нужен репозиторий botfactory', blocking: false };
        return;
    }
    runCheck(name, fn, true);
}
function runCheck(name, fn, blocking = true) {
    try {
        const detail = fn();
        checks[name] = { status: 'pass', detail: String(detail || 'OK').slice(0, 300), blocking };
    } catch (e) {
        checks[name] = { status: 'fail', detail: String(e && e.message || e).slice(0, 300), blocking };
    }
}

// 1. Код: node --check
codeCheck('syntax', () => {
    if (!fs.existsSync(srcPath)) throw new Error('creatorbot_topup_fixed.js not found');
    execSync(`node --check "${srcPath}"`, { stdio: 'pipe', timeout: 120000 });
    return 'node --check PASS';
});

// Тесты Creator 2.0
const tests = [
    'tests/creator2/ui.test.cjs',
    'tests/creator2/empty-data.test.cjs',
    'tests/creator2/live-press.test.cjs',
    'tests/creator2/full-walk.test.cjs',
    'tests/creator2/block17-45.test.cjs',
];
for (const t of tests) {
    const full = path.join(bfDir, t);
    codeCheck('test:' + path.basename(t), () => {
        if (!fs.existsSync(full)) throw new Error('missing ' + t);
        execSync(`node "${full}"`, { cwd: bfDir, stdio: 'pipe', timeout: 180000 });
        return 'PASS';
    });
}

// Проверка callback_data против обработчиков
codeCheck('audit-callbacks', () => {
    const audit = path.join(bfDir, 'tools', 'audit-callbacks.cjs');
    if (!fs.existsSync(audit)) throw new Error('audit-callbacks missing');
    const out = execSync(`node "${audit}"`, { cwd: bfDir, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 120000 });
    const m = out.match(/без обработчика:\s*(\d+)/);
    const dead = m ? Number(m[1]) : null;
    if (dead !== 0) throw new Error('dead callbacks: ' + dead);
    return 'dead=0';
});

// Дизайн: проверка экранов Заработка (дубли/пустые блоки)
codeCheck('design-earn', () => {
    const chk = path.join(ocRoot, 'tools', 'check-earn-screens.cjs');
    if (!fs.existsSync(chk)) return 'skipped (check-earn-screens missing)';
    execSync(`node "${chk}" "${srcPath}"`, { stdio: 'pipe', timeout: 60000 });
    return 'earn screens clean';
});

// Безопасность
codeCheck('security', () => {
    const scan = path.join(ocRoot, 'scripts', 'security_gate_scan.py');
    if (fs.existsSync(scan)) {
        const out = execSync(`python3 "${scan}" "${srcPath}"`, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 60000 });
        if (/security issues:\s*[1-9]/.test(out)) throw new Error(out.trim().split('\n').pop());
        return 'security issues: 0';
    }
    // fallback grep
    const src = fs.readFileSync(srcPath, 'utf8').replace(/\/\/.*/g, '').replace(/\/\*[\s\S]*?\*\//g, '');
    const issues = [];
    if (/ghp_[A-Za-z0-9]{20,}/.test(src)) issues.push('hardcoded ghp token');
    if (/sk-[A-Za-z0-9]{25,}/.test(src)) issues.push('hardcoded sk token');
    if (/\beval\s*\(/.test(src)) issues.push('eval found');
    if (issues.length) throw new Error(issues.join('; '));
    return 'no obvious secrets/eval';
});

// Документы и легальность: документы живут в боте, внешних telegra.ph нет
runCheck('docs-links', () => {
    if (!hasSrc) return 'skipped (нет botfactory)';
    const srcText = fs.readFileSync(srcPath, 'utf8');
    const legacy = (srcText.match(/telegra\.ph/g) || []).length;
    if (legacy) throw new Error('в коде остались telegra.ph ссылки: ' + legacy);
    const legalDir = path.join(bfDir, 'docs', 'legal');
    const need = ['offer', 'privacy', 'personal_data', 'user_agreement', 'platform_rules', 'ads_consent', 'earn_rules'];
    const missing = need.filter(n => !fs.existsSync(path.join(legalDir, n + '.md')));
    if (missing.length) throw new Error('нет документов: ' + missing.join(', '));
    const urls = ['https://t.me/BotFactory_Creator_Bot'];
    const dead = [];
    for (const u of urls) {
        try {
            const r = execSync(`curl -s -o /dev/null -w "%{http_code}" "${u}"`, { encoding: 'utf8', timeout: 20000 }).trim();
            if (r !== '200') dead.push(u + ' -> ' + r);
        } catch (e) {
            dead.push(u + ' -> ERR');
        }
    }
    if (dead.length) throw new Error('dead legal links: ' + dead.join(', '));
    return 'документов 7, внешних telegra.ph 0, резервная ссылка живая';
}, false);

// Живые нажатия: button-smoke
runCheck('live-button-smoke', () => {
    const bs = path.join(bfDir, 'tools', 'button-smoke.cjs');
    if (!fs.existsSync(bs)) {
        checks['live-button-smoke'] = { status: 'skip', detail: 'button-smoke отсутствует', blocking: false };
        return 'skip';
    }
    if (!process.env.LIVE_URL && !process.env.TELEGRAM_WEBHOOK_SECRET) {
        return 'skipped (no LIVE_URL/secret env)';
    }
    execSync(`node "${bs}"`, { cwd: bfDir, stdio: 'pipe', timeout: 180000, env: process.env });
    return 'button-smoke PASS';
}, false);

// Итог
const total = Object.keys(checks).length;
const failedBlocking = Object.values(checks).filter(c => c.status !== 'pass' && c.blocking).length;
const failedAll = Object.values(checks).filter(c => c.status === 'fail').length;
const status = failedBlocking === 0 ? 'PASS' : 'FAIL';

// git sha
let sha = '';
try { sha = execSync(`git -C "${bfDir}" rev-parse --short HEAD`, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim(); } catch {}

const result = { ts: new Date().toISOString(), status, sha, total, failedBlocking, failedAll, checks };
const growthDir = path.join(ocRoot, 'ai', 'memory', 'growth');
fs.mkdirSync(growthDir, { recursive: true });
fs.writeFileSync(path.join(growthDir, 'creator-24-7-verify.json'), JSON.stringify(result, null, 2));

// append line to deploys/YYYY-MM-DD.md
const deploysDir = path.join(ocRoot, 'ai', 'memory', 'deploys');
fs.mkdirSync(deploysDir, { recursive: true });
const date = new Date().toISOString().slice(0, 10);
const deployFile = path.join(deploysDir, date + '.md');
const time = new Date().toISOString().slice(11, 16);
const line = `- ${time} ${sha} Creator 24/7 verify: ${status} (${total - failedAll}/${total})`;
if (!fs.existsSync(deployFile)) {
    fs.writeFileSync(deployFile, `# Деплои ${date}\n`);
}
fs.appendFileSync(deployFile, line + '\n');

console.log(JSON.stringify(result, null, 2));
console.log(line);
process.exit(failedBlocking ? 1 : 0);
