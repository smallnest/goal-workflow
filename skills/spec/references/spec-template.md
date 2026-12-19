# Technical SPEC Template

Omit sections that add no information (never pad boilerplate). Keep prose dry, active-voice, and anchored to `GLOSSARY.md` terms without repeating the PRD or adding brittle line numbers.

```markdown
# SPEC: <Action-oriented title stating what this design delivers>

> Source PRD: <tasks/prd-*.md or issue link> | Target branch: <branch> | Date: <YYYY-MM-DD>

## 1. Summary and goals
One paragraph stating what this change builds, the core architectural constraint (for example, backward compatible or zero new runtime dependencies), and PRD coverage (`US-*`, `FR-*`).

## 2. Background and pain (when changing existing behavior)
Quote concrete code or behavioral pain points from the repo rather than adjectives.

## 3. Architecture and data model
- **Components and boundaries:** new or modified modules and the single responsibility each owns.
- **Data shapes and schema:** structs, types, tables, indexes, and valid state transitions.
- **Module interactions:** concise sequence or data flow naming the actor for each step.

## 4. Contracts and error handling
- **API, CLI, or public interface:** method, path, signature, request and response shapes, and auth rules.
- **Error taxonomy and failure modes:** exact error codes, retryability, fallback behavior, and idempotency guarantees.

## 5. Rationale and alternatives considered
| Decision | Chosen | Plausible rejected alternative(s) | Concrete cost or trade-off |
|---|---|---|---|
| ... | ... | ... | ... |

## 6. Compatibility and transition
- Breaking change? (`No (additive)` or exact blast radius, migration steps, rollout order, and compatibility plan).

## 7. Test seams and verification strategy
- **Agreed seams:** `<public boundary>` catches `<X>`, misses `<Y>`.
- **Requirement trace:** map every `US-*`, `FR-*`, and `AC-*` ID to a behavioral test or explicit manual proof at those seams. Call out any requirement deliberately left unverified.
- **Evidence record:** note whether verification will update `tasks/verification/<slug>.json` or another reproducible artifact.
- **Invariants (if applicable):** list algebraic or state invariants worth property-based testing (for example, round-trip, idempotency, conservation, or valid state transitions); omit for plain CRUD.

## 8. Implementation slices and open questions
- Suggested vertical slice order (prefactoring first, if any).
- Unresolved questions with decision owner and impact, plus every `[Assumption]` and its validation plan.
```

## Pre-Review Unslop Gate

Before presenting the draft, verify every item against [unslop-guide.md](./unslop-guide.md):
1. **No PRD or code echo:** deleted prose that merely repeats the PRD or narrates existing types.
2. **Shapes over prose:** state rules and error cases live in types, schemas, or tables rather than paragraphs.
3. **Zero speculative layers:** no one-caller wrappers, unused extension hooks, or redundant internal guards.
4. **Honest alternatives:** every rejected option in Section 5 is plausible and cites a concrete mechanism or cost.
5. **Dry, unambiguous writing:** zero AI filler words, one canonical term per entity, active voice with named actors, and no unanchored `"this"` or `"which"`.
6. **Zero `TBD` or `TODO`:** every open item is either resolved or placed in Section 8.
