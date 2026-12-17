---
name: implement-it
description: "Implement a single Issue, SPEC, or feature end-to-end with seam-first vertical TDD, build/lint/test verification, and an independent /review-it handoff. Triggers on: /implement-it, implement-it, implement issue, implement spec, 实现issue, 实现需求."
user-invocable: true
---

# implement-it — Seam-First Vertical Implementation

Deliver one Issue or focused SPEC cleanly in a single session, ending with real verification output and an independent review.

## Step 1: Load Context & Settle Data Shapes

1. Read `docs/agents/workflow.md` (tracker, default branch, build/typecheck/lint/test commands), `GLOSSARY.md`, and `docs/adr/` if present.
2. Fetch the target Issue/SPEC (`gh issue view`, `glab issue view`, or local `.md` file) and any referenced `tasks/prd-*.md` / `tasks/spec-*.md`.
3. Explore affected modules and identify:
   - **Core data shapes & invariants** (encode domain rules in types/state machines rather than scattered conditionals; push invalid-state guards to system boundaries).
   - **Test seams** (public interfaces where behavior is observable without mocking internals). If the seam is unclear, confirm it before writing tests.

## Step 2: Vertical TDD Loop (Red → Green)

Work one acceptance criterion at a time in vertical slices — never write all tests upfront against imagined shapes:
1. **Red:** write one behavioral test at the seam for the next criterion (or minimal repro script if no test harness fits) and **watch it fail** for the right reason.
2. **Green:** write the minimal production code to pass that test without speculative abstractions or dead config knobs.
3. **Property-based tests (conditional):** add focused, fixed-seed property/fuzz tests **only** when the slice has real invariants (e.g. parser/codec round-trip, idempotency, state-machine invariants, conservation/monotonicity in pure logic) and the repo already has a PBT library or native fuzz/quick support. Do not force PBT on plain CRUD/IO glue, do not add new dependencies just for PBT, and never restate implementation logic as a property.
4. **Anti-patterns to reject:**
   - Tests that mock internal collaborators or reach into private state.
   - Tautological assertions that recompute the expected value using the implementation's own logic (derive expectations from the spec/worked examples).

## Step 3: Full Verification

Run every check configured in `docs/agents/workflow.md` (build, typecheck, lint, full test suite, plus browser/CLI check for UI/CLI changes). Fix any failure and re-run until green. Never report "should pass" without command output.

## Step 4: Independent Review & Commit

1. **Never self-approve.** Invoke `/review-it` in a **fresh review subagent** (or separate review context) on the diff against the base/Issue.
   - If running inside a single-agent environment where spawning subagents is disabled, explicitly report `BLOCKED: independent review` rather than signing off on your own code.
2. Apply accepted findings, re-run affected tests + checks, and repeat review if code changed (max 2 rounds).
3. Stage only files belonging to this Issue and commit cleanly (`<brief description> (#<N>)`). Do not push, open a PR, or close the Issue unless `/ship-it` is requested.
