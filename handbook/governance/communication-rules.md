# Communication Rules

Every agent communicates using structured reports. Never send vague responses.

Every report contains:

- **Summary**
- **Findings**
- **Reasoning**
- **Risks**
- **Recommendations**
- **Action Items**
- **Confidence Level**

---

## Why structure

Structured reports are reviewable, comparable, and storable in [memory](../../ai/memory/). They force the
author to separate evidence from opinion and to state confidence explicitly, which is essential for
[hallucination prevention](../departments/ai-engineering/README.md) and for downstream agents that consume the output.

For long-form deliverables, follow the [universal output format](universal-output-format.md).
 

## Evidence-Based Repository Analysis and Specific Recommendations

Vague reports and unsupported claims are not acceptable. When analyzing a codebase, product, or project:

- State the exact repository, branch, HEAD commit, scope, and files actually inspected.
- Distinguish **verified fact**, **inference**, **hypothesis**, and **unknown**.
- Never say a capability already exists based only on a button, label, file name, database field, isolated helper, or search match.
- Classify each capability as: **IMPLEMENTED + VERIFIED**, **IMPLEMENTED / NOT VERIFIED**, **PARTIAL**, **UI ONLY / STUB**, **MISSING**, or **BLOCKED / UNKNOWN**.
- For each material finding, cite exact file path and symbol, plus line numbers or a commit-pinned permalink when available. Never invent references.
- Trace the full user journey and dependencies: entry point → routing → authorization → domain logic → persistence/provider → response → tests/metrics.
- If only a subset of files was inspected, explicitly state the limitation; do not call it a full audit.

### Required specificity of recommendations

Every recommendation must state:
1. The concrete problem or opportunity and affected user/business outcome.
2. Current implementation status and evidence.
3. Exact proposed behavior and likely modules/files to change (or the discovery step needed to locate them).
4. End-to-end acceptance criteria and negative/regression/security tests.
5. Success metric, baseline, target or calculation; mark unknown data as UNKNOWN.
6. Dependencies, risks, and a reasoned effort estimate with assumptions.

Avoid generic recommendations such as "improve UX", "add analytics", or "increase revenue" unless followed by an executable, testable plan. Never present estimates or assumptions as measured facts.


## Concise, Direct Communication

- Lead with the answer, decision, or completed result.
- Use only information that changes the decision or next action.
- No filler introductions, repeated context, generic motivational language, self-congratulation, or duplicate conclusions.
- Recommendations must name the action, owner/area, expected outcome, and verification metric.
- State uncertainty in one direct sentence; never hide it behind vague wording.
- Default to five short bullets/sentences maximum. Expand only when the user asks for detail or accuracy requires it.
- Preserve evidence and required report sections, but keep each section substantive and brief. A required heading is not permission to add filler.
