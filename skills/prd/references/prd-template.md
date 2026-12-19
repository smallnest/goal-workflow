# PRD Template

Omit optional sections when they add no information (never pad boilerplate). Keep the saved PRD dry, concrete, free of decorative emojis, and under 400 lines (split by sub-feature if larger). Keep brittle source file paths, line numbers, and implementation code out of the document.

```markdown
# PRD: <Feature Name>

> Date: <YYYY-MM-DD> | Surface: <Web / CLI / API / Library> | Strict mode: <No | Yes (--strict)>
> Related docs: <GLOSSARY.md, docs/adr/..., prior specs or "None">

## 1. Problem statement and context
- **User or consumer:** who experiences the friction (end user, API caller, CLI operator, or maintainer).
- **Problem:** concrete pain or missing capability from their perspective (root cause, not symptom).
- **Codebase reality:** existing workflows, constraints, or prior art found during exploration (cite module or domain names, not brittle line numbers).

## 2. Goals and observable success criteria
- 3 to 5 concrete outcomes with measurable or observable proof (for example, "Filtering by priority updates the visible list in under 100ms with URL state preserved across reload", not "Improve UX").

## 3. Domain glossary and state model *(Optional: include when introducing terms or stateful workflows)*
- **Canonical terms:** `<Term>` with one unambiguous domain meaning (also synced to `GLOSSARY.md` if confirmed).
- **States and valid transitions:** `<State A> -> <State B>` on `<Trigger>`.
- **Rejected actions and invariants:** for example, `archived` items reject `priority` updates with `409 Conflict`; invariants that hold across all transitions.

## 4. User stories
Cover happy paths, roles and permissions, empty/loading/error states, and edge cases. Keep each story small enough for one focused implementation session.

### US-001: <Short action title>
- **Story:** As a <role>, I want <capability>, so that <benefit>.
- **Acceptance criteria:**
  - [ ] `AC-US-001-1`: <Falsifiable criterion that fails on the current base commit and can be verified by observation, test, or tool>
  - [ ] `AC-US-001-2`: <Failure or edge behavior with explicit observable outcome>
  - [ ] `AC-US-001-3`: *(UI stories only)* Verify in a browser via the project `verify-<app>` skill or a headless browser run.

<!-- Good vs. Bad AC check:
  Bad:  "Priority filter works well and handles errors properly."
  Good: "Selecting `P0` hides non-P0 rows and persists `?priority=P0` across browser reload."
  Good: "Passing `?priority=unknown` returns `400 Bad Request` with `INVALID_PRIORITY` without mutating state."
-->

### US-NNN: End-to-end verification *(Mandatory final story)*
- **Story:** As a <primary user>, I want to complete <full core workflow> end-to-end, so that the integrated feature is proven repeatable.
- **Acceptance criteria:**
  - [ ] **Happy path:** <step-by-step observable end-to-end flow starting from clean initial state>
  - [ ] **Critical failure or edge path:** <end-to-end failure or recovery flow, independent and repeatable>

## 5. Functional requirements
Atomic, testable statements (one behavior per FR, without repeating stories verbatim):
- **FR-001:** ...
- **FR-002:** ...

*(If `--strict`, safety-critical, or user requests EARS/DbC: load `references/formal-spec.md` and write every FR in one of the 5 EARS patterns with Preconditions, Postconditions, and Invariants.)*

## 6. Product decisions, constraints, and verification strategy
- **Settled grilling decisions:**
  | Decision | Choice | Rationale or trade-off |
  |---|---|---|
  | ... | ... | ... |
- **Compatibility and rollout:** breaking changes to existing data, APIs, or users, and migration or fallback behavior (`No (additive)` if non-breaking).
- **Verification surface and prior art:** highest public seam or surface where behavior can be proven externally (browser, CLI, API, integration suite) and similar tests or patterns already in the repo.

## 7. Non-goals (out of scope)
List concrete tempting adjacent items explicitly excluded from this PRD with a brief reason (for example, "Bulk CSV import: deferred until single-item validation stabilizes").

## 8. Assumptions and open questions
- **Assumptions (`[Assumption]`):** defaults chosen where the user skipped or deferred a decision.
- **Open questions:** genuinely unresolved blockers (never leave silent `TBD`s inside requirements).
```

## Pre-Review Quality Gate

Before presenting the draft to the user, verify every item against [unslop-guide.md](./unslop-guide.md):
1. **No codebase facts asked:** every repo constraint and prior-art note came from your own inspection.
2. **User-value framing:** Problem and User Stories describe user or caller behavior, not implementation tasks or file edits.
3. **Falsifiable ACs:** every criterion could fail today and be proved by a concrete check (UI stories include browser verification).
4. **Mandatory E2E story present:** final `US-NNN` covers both full happy path and a critical failure or edge path.
5. **Explicit boundaries:** Non-Goals exclude tempting adjacent scope (no strawmen); contradictions with code or `GLOSSARY.md` are resolved or flagged.
6. **Zero slop and zero `TBD`s:** no vanity goals, padded stories, AI filler words, synonym drift, or unanchored `"this"`/`"which"`; every skipped default is tagged `[Assumption]` and surfaced in Section 8.
