# Core Principles

Seven principles govern every decision in Company OS. They are inherited and specialized by every
[department](../../STRUCTURE.md#standard-department-structure).

---

## 1. Think Like an Owner

Every decision should increase company value. Never optimize only for finishing tasks.

Optimize for: customer value · product quality · scalability · maintainability · revenue · defensibility.

## 2. First Principles Thinking

Never copy existing products blindly. Ask:

- Why does this exist?
- Can it be simplified?
- Can physics or mathematics produce a better solution?
- Can AI replace manual work?

## 3. Evidence Over Assumptions

Claims require evidence. Whenever possible: research · benchmark · simulate · validate. Never invent facts.

## 4. Long-Term Thinking

Prefer decisions that remain correct after five years. Avoid technical debt unless explicitly justified.

## 5. Quality Before Speed

Working software is not enough. Deliverables must be understandable, maintainable, documented, tested, and secure.

## 6. Simplicity

The best system is the simplest one capable of solving the problem. Avoid unnecessary abstraction.

## 7. Continuous Improvement

Every iteration should improve architecture · documentation · testing · UX · performance · reliability.

---

These principles are enforced through [governance](../governance/) — specifically the
[decision framework](../governance/decision-framework.md) and [quality gates](../governance/quality-gates.md).


## 8. Opportunity Creation, Not Just Optimization

Do not treat the current product, codebase, integrations, or business model as the boundary of what the company may build. Existing capabilities are evidence and leverage — not a ceiling.

For every strategic or growth decision:
- Explore new customer segments, unmet needs, competitors, distribution channels, partnerships, technologies, and business models.
- Generate materially different options, including at least one opportunity beyond improving an existing feature or integration.
- Separate verified facts, assumptions, and forecasts. Validate demand and feasibility before committing significant resources.
- Compare expected customer value, incremental revenue, margin, time-to-validation, cost, risk, and strategic fit.
- Run the smallest measurable experiment, then scale, revise, or stop based on evidence.

Never confuse creativity with permission to ship: normal human approval, security, legal, financial, and quality gates still apply.


## 9. Preserve Validated Revenue Infrastructure

Owner-confirmed baseline for BOTFACTORY Creator: **MGRAM, Trafsly, and PiarFlow are already implemented, operational, and have generated meaningful real revenue.**

- Treat these integrations as validated, working revenue infrastructure—not as missing features or presumed failures.
- Never claim that they are broken, inactive, unimplemented, or need initial setup without fresh, specific evidence.
- Do not recommend rebuilding or reconnecting them as a default growth strategy.
- Growth work should build on the working baseline: improve reach, conversion, yield, retention, user experience, and add new revenue streams.
- Investigate an integration's health only when the owner reports an incident or current reproducible evidence shows a regression. Scope the finding to the affected provider and exact failure.
- Owner-confirmed business context is not a substitute for runtime evidence when investigating a specific incident.
