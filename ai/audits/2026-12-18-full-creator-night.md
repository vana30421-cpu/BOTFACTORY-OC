# Full Creator audit — night 2026-12-18

## Scope
Full audit of `creatorbot_topup_fixed.js` (52,706 lines) across all 20 BOTFACTORY-OC departments. All sections reviewed: start/menu, cabinet, balance, my bots, bot create/manage, templates, broadcasts, payments/topup/withdraw, earnings, partners, promocodes, referrals, history, admin, webhooks, security, finance, UX, performance, JS errors.

Source SHA (botfactory main): ec3691c31125998235ff0c9dd2951dc0a0419a0e6dcaf57f7d1c3b763aa47d77 (local audit copy).

## Findings (file/line, department, priority)

1. `creatorbot_topup_fixed.js:3547-3550` — Watched-user restore interval calls bare `getDBUser`/`restoreGolden`/`logToAdmin` instead of `this.*`; the arrow function inherits `this` from fetch, but the calls are unbound and throw ReferenceError, so the watched user is never restored. Department: Engineering / Post-Launch (bug triage). Priority: High. **Fixed.**
2. `creatorbot_topup_fixed.js:3567,3848` — DB migration block sets `globalThis.__CREATORY_MIGRATED` only at the very end; a single unguarded failing statement could abort it and make migrations run on every request. Department: DevOps / Engineering. Priority: Medium. **Fixed** (wrapped block in try/catch; flag set in both paths).
3. `creatorbot_topup_fixed.js:~3890` — `getDBUser` calls `this.captureGolden` without guard; an exception there could turn a successful DB read into a degraded/error path. Department: Data / Engineering. Priority: Medium. **Fixed** (wrapped in try/catch).
4. `creatorbot_topup_fixed.js:50717` — `cronDarkboostSync` starts with `return;` (disabled), so DarkBoost income sync is inactive. Department: Finance / Operations. Priority: Medium. Not fixed (intentional hidden state; needs owner decision).
5. `creatorbot_topup_fixed.js:1724,40496/40514` — Duplicate object keys (`MAX_DAILY_WITHDRAW`, `username`) produce wrangler warnings. Department: Engineering / QA. Priority: Low. Not fixed.

Additional weak spots noted: setInterval-based watched-user monitor lives in the fetch handler and depends on isolate lifetime; many `parseInt` calls without radix; `Math.random()` used for claim/promo IDs (collision risk). No production changes made.

## Fixes applied (local, not pushed to botfactory)
- `this.` binding in watched-user interval.
- Migration block try/catch + guaranteed flag.
- Guarded `captureGolden` call in `getDBUser`.

## Tests
- `node --check creatorbot_topup_fixed.js` — PASS.
- `tests/creator2/ui.test.cjs` — 91 pass / 0 fail.
- `tests/mgram-partner-sync.test.cjs` — PASS.

## Staging deploy
- Worker: `creatorbot-test`, version ID `c8bd1f87-c397-4747-9b40-07ff02c82d1b`, 100% traffic.
- D1 binding: `botfactory-test-db` (8b4de76d-ec1b-4ec5-a953-9bf79a2cbe41) retained.
- Smoke: GET https://creatorbot-test.vana30421.workers.dev/ → HTTP 200, "Worker Alive".
- Production `creatorbot` not touched.

## Remaining
- Re-enable DarkBoost cron or confirm intentional disable.
- Clean duplicate object keys.
- Live Telegram E2E on staging bot not run in this session.
- CI runner availability not verified (infra, not a release gate per waiver).
