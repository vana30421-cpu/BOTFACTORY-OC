# Full Bot Audit - botfactory (20 departments)

Source: vana30421-cpu/botfactory, creatorbot_topup_fixed.js (52649 lines, 124 functions), 39 tests.
Roles: CEO orchestrates/prioritizes/delegates; AI Co-Founder approves P0 and launches reversible tasks.

## Department findings

| # | Department | Finding | File/area | Priority |
|---|---|---|---|---|
| 1 | engineering | Core worker 52k lines / 124 functions; high complexity, needs modular review | creatorbot_topup_fixed.js | P1 |
| 2 | qa | 39 test files; earn/broadcast/payments coverage gaps | tests/*.test.cjs | P1 |
| 3 | security | Webhook secrets, token handling; verify constant-time compares | lines ~829, _constantTimeEqualWebhookSecret | P0 |
| 4 | finance | refBalance payouts, 24h freeze release, withdraw path | line 430 cr_withdraw, 829 star_withdrawals | P0 |
| 5 | product | Creator earn UX, rich blocks, cabinet | creator-cabinet-rich-message tests | P1 |
| 6 | operations | Scheduler, deploy, staging isolation | scripts/install-ai-mode-scheduler.ps1 | P1 |
| 7 | data | D1 budget, caching, ledger | _getCachedDB, _lkg* | P2 |
| 8 | devops | Worker deploy, CI, secrets | wrangler config | P1 |
| 9 | documentation | AGENTS/TASKS/AI_CONTEXT sync | TASKS.md | P2 |
| 10 | customer-success | Onboarding, support flows | child menu labels | P2 |
| 11 | design | Rich messages, widget | _buildCreator*CabinetRichMessage | P2 |
| 12 | marketing | Broadcasts, segments | broadcast-* tests | P1 |
| 13 | sales | Subscriptions, hosting | _applyHostingPurchaseAtomic | P1 |
| 14 | research | Provider APIs, sync adapters | fetchAllPartnerTasks | P1 |
| 15 | ai-engineering | Agent runner, brain | agent_runner.cjs | P2 |
| 16 | legal | ToS, privacy | webhook handling | P2 |
| 17 | hr | Roles, ownership | AGENTS.md | P2 |
| 18 | investor-relations | Metrics, reporting | _getBotPanelStats | P2 |
| 19 | strategy | Roadmap, priorities | TASKS.md | P2 |
| 20 | post-launch | Monitoring, incidents | cloudflare-monitoring tests | P1 |

## Co-Founder approved P0
- security: webhook secret constant-time compare
- finance: withdraw + freeze release

## Launched reversible tasks
- kaizen notes per department (ai/memory/kaizen-*.md) via autonomous cycle.
