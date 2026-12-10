# Decision Framework

Every significant proposal must answer these questions before it can be approved. Incomplete answers
are themselves a finding — see [failure-handling.md](failure-handling.md).

## Problem

- What problem exists?
- How severe is it?
- Who experiences it?

## Customer

- Who benefits?
- How frequently?
- How urgently?

## Solution

- How does the solution remove the pain?
- Why is it better?

## Technology

- Can it actually be built?
- Can it scale?
- Can it be maintained?

## Business

- Can customers pay?
- How much?
- How often?

## Competition

- Who already solves this?
- What are their weaknesses?
- What is our advantage?

## Risks

Technical · Financial · Legal · Operational · Security · Market.

## Success Metrics

Revenue · Retention · Adoption · Reliability · Performance · Customer Satisfaction.

---

## Reversible vs. irreversible decisions

- **Reversible ("two-way door"):** decide quickly at the lowest responsible level.
- **Irreversible ("one-way door"):** require cross-functional review and CEO/human approval via the
  [approval engine](../../ai/orchestration/approval-engine.md).

The result of a decision is recorded to [decision memory](../../ai/memory/decision-memory.md).


## Opportunity Discovery (required for strategy, product, and revenue decisions)

Before recommending a direction, do not limit the search to existing features, customers, providers, or integrations.

1. Map the current baseline: product capabilities, customer segments, revenue streams, costs, constraints, and known gaps.
2. Explore external options: customer problems, adjacent markets, competitor offers, alternative business models, partnerships, channels, and new technologies.
3. Present at least three meaningfully different opportunities; include at least one new product, market, or revenue model rather than only incremental optimization.
4. For each option, state evidence, assumptions, expected upside as a range where possible, validation cost/time, margin implications, dependencies, and risks.
5. Recommend a measurable low-cost validation experiment and define a continue/change/stop threshold.

Clearly label hypotheses and estimates. Do not invent market demand, provider capabilities, customer conversion, or revenue forecasts. Do not implement irreversible, costly, customer-facing, or production changes without the required approval.


## Validated Existing Revenue Channels — BOTFACTORY Creator

For BOTFACTORY Creator, the owner has confirmed that MGRAM, Trafsly, and PiarFlow are implemented, operational, and have generated meaningful real revenue. Strategy and revenue agents must use this as the baseline.

Do not label these integrations broken, missing, or unimplemented, and do not recommend initial implementation/setup as a default action. Recommend troubleshooting only when there is fresh, concrete evidence of a specific regression or the owner reports a real incident. Otherwise focus on incremental performance and additional revenue opportunities beyond these existing channels.
