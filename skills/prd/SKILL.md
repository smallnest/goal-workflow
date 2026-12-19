---
name: prd
description: "Generate an unslopped, falsifiable Product Requirements Document (PRD) via codebase-grounded decision-tree grilling, active domain-model sharpening, experience-first pushback, and an E2E test story. Supports optional --strict mode for EARS syntax and Design-by-Contract. Supports --lite. Triggers on: /prd, create a prd, write prd, plan this feature, 写PRD, 需求文档, 需求分析."
user-invocable: true
---

# prd: Product Requirements Document

Turn a feature idea into an unambiguous, testable PRD saved to `tasks/prd-<feature-name>.md`.

## Non-negotiable rules

1. **No implementation:** never edit production code or start implementing. Your deliverable is the PRD (plus confirmed `GLOSSARY.md` updates if domain terms crystallise).
2. **Facts are yours; decisions are the user's:** inspect the codebase (read-only search or a fresh read-only subagent for broad scans) before asking anything. Never quiz the user on facts the repo already answers.
3. **No silent assumptions:** drive the decision frontier to empty, or visibly tag every skipped default `[Assumption]`.
4. **Candor over sycophancy:** push back when a request treats a symptom, bloats the core loop, contradicts code or `GLOSSARY.md`, or trades user delight for implementation convenience. Recommending *"No"* or *"cut from v1"* is valid.

## Choose depth

Use `--lite` for a scoped request or select it automatically for one reversible change with clear acceptance and no migration, security or cross-service impact. Inspect the repo first. Write only the goal, boundaries and observable acceptance criteria with stable IDs. Preserve source IDs and flag assumptions. Ask only about blocking decisions. Present and save to `tasks/prd-<feature-name>.md` on confirmation, then stop. Skip the full template and interview.

For other requests follow the standard steps below. `--strict` takes precedence over Lite and requires EARS requirements, contract preconditions, postconditions, invariants and traceable tests.

## Step 1: Ground and frame (before asking anything)

1. Read `docs/agents/workflow.md`, `GLOSSARY.md`, and `docs/adr/` (if present) to ground in the repo's real vocabulary, surfaces, and constraints.
2. Scan affected modules, schemas, APIs, UI patterns, and existing tests or prior art.
3. Open your first reply with a crisp 2 to 4 line **Framing Summary** in your own words. **Do not parrot the user's solution phrasing.** Translate any proposed implementation back into the underlying problem and desired goal:
   - Who the user or consumer is, the root pain being solved, and the outcome they want.
   - Codebase constraints, prior art, and any contradiction with existing code or `GLOSSARY.md`.
   - The smallest scope that solves the core problem. Invite the user to correct this framing before answering Round 1 (and if the prompt could name 2 or 3 distinct problems, list those interpretations to settle *which problem* first before asking downstream questions).

## Step 2: Frontier grilling and domain sharpening

Model unresolved **decisions** as a dependency tree and interview the user in **rounds**. Ask only the current **frontier** (questions whose prerequisites are settled); hold downstream questions that depend on open choices for later rounds.

For non-trivial or multi-round features, load [references/grilling-guide.md](./references/grilling-guide.md) and apply these disciplines:

1. **Sharpen domain language and state model:** challenge overloaded terms (*"account" = Customer or User?*), walk concrete edge scenarios, pin down valid states, transitions, and rejected actions, and propose `GLOSSARY.md` updates (pure domain terms, zero implementation details). Flag an ADR candidate only if a choice is hard to reverse, surprising without context, and a real trade-off.
2. **Probe what was not mentioned:** stress-test the core loop and UX bloat, failure modes (empty/error states, permissions, idempotency, concurrency), compatibility and rollout, concrete Non-Goals, and external observable proof (*"what proves this works?"*).
3. **Check instead of guessing:** settle empirical questions by inspecting the code; save rounds for genuine product or preference decisions.

Format each frontier round (or use structured multi-choice prompts when supported) so `"yes"` accepts your recommendations:

```markdown
❓ **Q1** - **<Decision title>**: <concise question with trade-offs and concrete options>
➡️ Recommended: <default choice so "yes" accepts it>
```

- **Scale to complexity:** 1 quick round (2 to 3 questions) for a crisp scoped change; continue rounds until the **frontier is empty** for complex features.
- **Shared understanding recap:** before drafting after multi-round grilling, restate the final problem, goal, and core behavior in your own words (not parroting the original prompt) alongside settled decisions, canonical terms, and Non-Goals.
- **Escape hatch:** if the user skips (*"just write it"*) or stays vague after one probe, choose opinionated defaults, tag each `[Assumption]`, and surface them during review.

## Step 3: Author the PRD

Follow [references/prd-template.md](./references/prd-template.md). Omit sections that do not apply (never pad boilerplate) and keep the PRD under 400 lines (split by sub-feature if larger):

1. **User-perspective framing:** state the Problem Statement and Solution from the user or caller's perspective. Keep brittle source file paths, line numbers, and implementation tasks out of the PRD.
2. **Exhaustive, falsifiable user stories (`US-001`, `US-002`, ...):** assign stable IDs and acceptance IDs (`AC-US-001-1`, ...) once written and never renumber them during review. Cover happy paths, roles and permissions, empty and error states, and edge cases; size each story for one focused session:
   - **Description:** `As a <user>, I want <capability>, so that <benefit>.`
   - **Acceptance criteria (`AC-US-001-1`, ...):** every criterion must fail on the base commit and be observable, testable, or tool-verifiable (reject vague prose like *"works well"*). UI stories MUST include browser verification (`Verify in a browser via the project verify-<app> skill or a headless browser run`).
   - **Mandatory final E2E story (`US-NNN`):** covers the full happy path plus at least one critical failure or edge path end-to-end, independent and repeatable.
3. **Atomic functional requirements (`FR-001`, `FR-002`, ...):** one verifiable behavior per FR, without repeating user stories verbatim.
   - **Strict/Formal mode (`--strict`, safety-critical, or user requests EARS/DbC):** read [references/formal-spec.md](./references/formal-spec.md) and write every FR using one of the 5 EARS patterns with a Preconditions, Postconditions, and Invariants contract.
4. **Explicit boundaries and zero `TBD`s:** state 3 to 5 measurable **Goals and Success Metrics**, record settled grilling decisions (with rationale), compatibility constraints, concrete **Non-Goals**, and surface every `[Assumption]` or unresolved item in **Open Questions**.

## Step 4: Unslop audit, review, and route

1. Before presenting the draft, run an explicit unslop pass against [references/unslop-guide.md](./references/unslop-guide.md) and the **Pre-Review Quality Gate** in [references/prd-template.md](./references/prd-template.md). Cut vanity goals, padded stories, implementation leakage, AI vocabulary, synonym drift, decorative emojis, and generic filler.
2. Present the draft highlighting key settled decisions and trade-offs, any `[Assumption]`s, and any proposed `GLOSSARY.md` or ADR candidates. Ask: *"Review the PRD. Reply OK to save, or tell me what to adjust."*
3. On confirmation, save to `tasks/prd-<feature-name>.md` (create `tasks/` if missing; confirm filename if unclear) and apply any confirmed `GLOSSARY.md` updates.
4. Route next steps:
   - Fits in one focused session? → `/implement-it tasks/prd-<feature-name>.md`
   - Non-trivial architecture, data-shape forks, or test-seam alignment? → `/spec tasks/prd-<feature-name>.md` → `/to-issues`
   - Ready to slice vertically into tickets? → `/to-issues tasks/prd-<feature-name>.md`
