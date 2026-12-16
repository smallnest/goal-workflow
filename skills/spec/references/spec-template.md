# Technical SPEC Template

```markdown
# SPEC: <Action-oriented title — what this design delivers>

> Source PRD: <tasks/prd-*.md or issue link> | Target branch: <branch> | Date: <YYYY-MM-DD>

## 1. Summary & Goals
One paragraph stating what is built, the core architectural constraint/promise (e.g. backward compatible, no new runtime dependency), and PRD coverage (`US-*`, `FR-*`).

## 2. Background & Pain (when changing existing behavior)
Quote real code/behavior pain points from the repo rather than adjectives.

## 3. Architecture & Data Model
- **Components & boundaries:** new/modified modules and their responsibilities (no brittle line numbers).
- **Data shapes / Schema:** structs/types, tables/indexes, valid state transitions.
- **Module interactions:** concise sequence or data flow.

## 4. Contracts & Error Handling
- **API / CLI / Public interface:** method/path/signature, request & response shapes, auth.
- **Error taxonomy & failure modes:** error codes, retryability, graceful degradation, idempotency.

## 5. Rationale & Alternatives Considered
| Decision | Chosen | Rejected Alternative(s) | Why Rejected |
|---|---|---|---|
| ... | ... | ... | ... |

## 6. Compatibility & Transition
- Breaking change? (`No — additive` or explicit blast radius + migration / feature-flag rollout plan).

## 7. Test Seams & Verification Strategy
- **Agreed seams:** `<public boundary>` — catches `<X>`, misses `<Y>`.
- **Acceptance mapping:** map each `US-*` / `FR-*` to behavioral tests at those seams (plus E2E story).

## 8. Implementation Slices & Open Questions
- Suggested vertical slice order (prefactoring first, if any).
- Unresolved questions & explicit assumptions.
```
