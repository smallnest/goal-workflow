---
name: spec
description: "Turn a PRD or conversation into a concise, unslopped technical SPEC and design decision doc covering architecture, data shapes, API contracts, public test seams, rejected alternatives, and compatibility costs. Supports --lite. Triggers on: /spec, prd-to-spec, to-design, to-spec, technical spec, design doc, 设计文档, 技术方案, 规格说明."
user-invocable: true
---

# spec: Technical Specification and Design Rationale

Bridge the PRD (*what*) and implementation (*how*) with one crisp, concrete artifact covering data shapes, contracts, public test seams, and real architectural trade-offs.

## Choose depth

Use `--lite` for a scoped request or select it automatically for one reversible change with clear acceptance and no migration, security or cross-service impact. Inspect the repo first. Write only the goal, boundaries and observable acceptance criteria with stable IDs. Include the affected interface and one public test seam in the boundary. Preserve source IDs and flag assumptions. Ask only about blocking decisions. Present and save to `tasks/spec-<feature-name>.md` on confirmation, then stop. Skip the full template and interview.

For other requests follow the standard steps below. `--strict` takes precedence over Lite and requires EARS requirements, contract preconditions, postconditions, invariants and traceable tests.

## Step 1: Ground in reality

1. Read `docs/agents/workflow.md` (if missing, suggest `/goal-workflow-setup` and probe the repo directly), `GLOSSARY.md`, and `docs/adr/` if present.
2. Locate the source PRD (`tasks/prd-*.md`), linked issue, or current conversation context.
3. Scan affected modules, schemas, API conventions, test patterns, and pain-point code so every claim cites repository reality rather than guesses.

## Step 2: Settle design forks and test seams

When a genuine architectural fork exists, sketch two distinct shapes (types, module boundaries, state ownership) and favor the shape where each piece of state has one owner, each task has one way to do it, and callers need to know least.

Ask only about real engineering forks not settled by the PRD or codebase (maximum 3 to 5 questions, recommended option first). Propose public **test seams** before specifying details:

- Propose 1 to 2 highest public seams where tests verify behavior without mocking internals.
- State **what each seam catches** and **what it misses**.
- Wait for user confirmation on seams and major design forks before authoring the SPEC.

## Step 3: Author the SPEC (zero slop)

Follow [references/spec-template.md](./references/spec-template.md) and omit sections that do not apply (for example, pure additive features need one line for Compatibility). Enforce these rules:

- **Preserve traceability:** carry PRD `US-*`, `FR-*`, and `AC-*` IDs forward, or assign stable `REQ-*` IDs when starting from conversation. Never renumber them during review.
- **Encode constraints in shapes, not prose:** specify entities, state machines, schemas, and error taxonomy so illegal states are unrepresentable; delete prose that merely restates types or the PRD.
- **No speculative layers:** reject extra one-caller wrappers, future-proofing hooks, or defensive guards on trusted internal paths.
- **Keep brittle file paths and code out:** paths rot fast. Exception: inline a short snippet only when it encodes a state machine, reducer, schema, or type shape more precisely than prose.
- **Make Rationale honest:** list at least one plausible rejected alternative with its concrete cost or mechanism (no strawmen); omit Rationale for trivial CRUD.
- **Own Compatibility and migration:** if breaking, state the blast radius, migration steps, and rollout order upfront.
- **Separate facts from assumptions:** cite observed repository behavior for technical claims; mark unverified constraints `[Assumption]`.
- **No `TBD` or `TODO`:** resolve each item or move it to `Open Questions` with an owner and impact.

## Step 4: Unslop audit, review, and save

1. Before presenting, run an explicit unslop pass against [references/unslop-guide.md](./references/unslop-guide.md) and the **Pre-Review Unslop Gate** in [references/spec-template.md](./references/spec-template.md). Delete generic filler, PRD restatements, AI vocabulary, synonym drift, and unnamed actors.
2. Present the draft focusing on chosen **test seams**, **rejected alternatives**, **compatibility risks**, and **unresolved assumptions**.
3. Save on confirmation to `tasks/spec-<feature-name>.md` (or publish to the configured issue tracker if requested).
4. Suggest the next step: `/to-issues tasks/spec-<feature-name>.md` (or `/implement-it tasks/spec-<feature-name>.md` if the whole spec fits one session).
