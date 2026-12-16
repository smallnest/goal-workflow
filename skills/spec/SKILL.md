---
name: spec
description: "Turn a PRD or conversation into a technical SPEC and design decision doc — architecture, data shapes, API contracts, pre-agreed test seams, rejected alternatives (Rationale), and Compatibility/migration costs. Consolidates technical specification and Go-style design proposals. Triggers on: /spec, prd-to-spec, to-design, to-spec, technical spec, design doc, 设计文档, 技术方案, 规格说明."
user-invocable: true
---

# spec — Technical Specification & Design Rationale

Bridge the PRD (*what*) and implementation (*how*) with one crisp artifact covering contracts, test seams, and architectural tradeoffs.

## Step 1: Load Context & Ground in Reality

1. Read `docs/agents/workflow.md` (if missing, suggest `/goal-workflow-setup` and probe the repo directly), `GLOSSARY.md`, and `docs/adr/`.
2. Locate the source PRD (`tasks/prd-*.md`, an issue URL/ID, or current conversation context).
3. For existing codebases, scan relevant modules, schemas, API conventions, test patterns, and real pain-point code so the spec fits the system and cites reality rather than hypotheticals.

## Step 2: Settle Genuine Design Forks & Test Seams

Ask only about real engineering forks not settled by the PRD or codebase (max 3–5 questions, recommended option first). Explicitly agree on **test seams** before specifying details:

- Propose the highest public seam(s) where behavior can be tested without mocking internals (ideal count: 1–2 seams).
- For each seam, note **what it catches** and **what it misses**.
- Wait for user confirmation on seams and major design forks before finalizing.

## Step 3: Author the SPEC

Follow [references/spec-template.md](./references/spec-template.md). Omit sections that don't apply (e.g., pure additive features need only one line for Compatibility). Enforce these rules:

- **Name data shapes & boundaries first:** specify entities, state machines, API schemas, and error taxonomy clearly enough to code against.
- **Keep file paths and code snippets out** (paths rot fast). Exception: inline a short prototype snippet if it encodes a state machine, reducer, or type shape more precisely than prose.
- **Make Rationale honest:** list at least one **rejected alternative** and why it lost (for trivial CRUD, omit Rationale bloat).
- **Own Compatibility & migration:** if breaking, state the blast radius, migration steps, and rollout order upfront.
- **No `TBD` / `TODO`:** either resolve or place in `Open Questions`.

## Step 4: Review & Save

1. Present the draft focusing on: chosen **test seams**, **rejected alternatives**, and **compatibility risks**.
2. Save on confirmation to `tasks/spec-<feature-name>.md` (or publish to the configured issue tracker if requested).
3. Suggest next step: `/to-issues tasks/spec-<feature-name>.md` (or `/implement-it` directly if the whole spec fits one session).
