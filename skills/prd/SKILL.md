---
name: prd
description: "Generate a Product Requirements Document (PRD) via codebase-grounded decision-tree grilling, falsifiable user stories, and an E2E test story. Supports optional --strict mode for EARS syntax and Design-by-Contract. Triggers on: /prd, create a prd, write prd, plan this feature, 写PRD, 需求文档, 需求分析."
user-invocable: true
---

# prd — Product Requirements Document

Turn a feature idea into an unambiguous PRD saved to `tasks/prd-<feature-name>.md`. **Do not start implementing.**

Before grilling, read `docs/agents/workflow.md`, `GLOSSARY.md`, and `docs/adr/` (if present) so requirements match the repo's real vocabulary and constraints.

## Step 1: Settle Facts Yourself, Then Grill the Frontier

Finding facts in the codebase (existing endpoints, schemas, auth model, UI patterns) is **your** job, never the user's. Dispatch a read-only search/subagent if needed before asking anything.

Model unresolved **decisions** as a dependency tree and ask in rounds, covering only the current **frontier** (questions whose prerequisites are settled):

```markdown
❓ **Q1** — **<Decision title>**: <concise question with trade-offs>
➡️ Recommended: <default choice so "yes" accepts it>
```

- Scale to complexity: 2–3 questions for well-scoped features; more rounds only while genuine design forks remain.
- Never ask filler questions for dimensions already settled by the prompt or repo.
- If the user skips questions ("just write it"), assume sensible defaults, tag them `[Assumption]`, and highlight them during review.

## Step 2: Author the PRD

Keep the document tight (< 400 lines; split by sub-feature if larger). Use these sections:

1. **Overview** — plain-language problem & goal (no jargon without explanation).
2. **Goals** — 3–5 concrete, measurable outcomes.
3. **User Stories (`US-001`, `US-002`, ...)** — each small enough for one focused session:
   - **Description:** `As a <user>, I want <capability> so that <benefit>.`
   - **Acceptance Criteria:** every criterion must be observable, testable, or tool-verifiable (reject vague criteria like "works well").
     - UI stories MUST include: `Verify in a browser (e.g., via the project verify-<app> skill or headless browser run)`.
   - **Mandatory final E2E story (`US-NNN`):** covers the full happy path plus at least one critical failure/edge path end-to-end, independent and repeatable.
4. **Functional Requirements (`FR-1`, `FR-2`, ...)** — concise, atomic, testable statements (one behavior per FR).
   - **Strict/Formal mode (`--strict`, safety-critical, or when user requests EARS/DbC):** read [references/formal-spec.md](./references/formal-spec.md) and write every FR in an EARS pattern with a Preconditions / Postconditions / Invariants contract.
5. **Non-Goals (Out of Scope)** — explicit boundaries to prevent scope creep.
6. **Design & Technical Notes (Optional)** — constraints, integration points, reusable modules discovered in Step 1.
7. **Open Questions** — anything still unresolved.

## Step 3: Review, Save, and Route

1. Present the draft and ask: *"Review the PRD — reply OK to save, or tell me what to adjust."*
2. Save to `tasks/prd-<feature-name>.md` (create `tasks/` if missing).
3. Suggest next steps:
   - Fits in one session? → `/implement-it tasks/prd-<feature-name>.md`
   - Non-trivial architecture or design forks? → `/spec` (optional) → `/to-issues`
   - Ready to slice into tickets? → `/to-issues`
