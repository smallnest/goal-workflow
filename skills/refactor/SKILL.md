---
name: refactor
description: "Surgical, behavior-preserving code refactoring (Fowler catalog) with characterization tests, decision cards, counter-pressure checks against speculative abstractions, and small-step commit verification. Triggers on: /refactor, refactor, 重构, clean up, extract method, simplify."
user-invocable: true
---

# refactor — Small-Step Surgical Refactoring

Improve code structure without changing observable behavior. Never mix refactoring with feature changes.

## Golden Rules

1. **Preserve behavior:** external behavior and test outcomes stay identical; otherwise it is a rewrite.
2. **Characterization tests first:** if the target lacks behavioral tests at its public seam, write them before touching code.
3. **Small verifiable steps:** one refactoring operation → compile → run tests → commit.
4. **One thing at a time:** refactor on a clean branch; separate preparatory refactoring from feature edits.
5. **Know when NOT to refactor:** leave stable code that won't change alone; if code is fundamentally broken, propose a scoped rewrite rather than disguising it as refactoring.

## Step 1: Decision Card & Counter-Pressure Check

Before choosing a technique, record one decision card:
- **Primary smell & evidence:** one root cause (`file:line`, callers, change history, or benchmark baseline — never split one cause across overlapping principles).
- **Primary lens:** `Responsibility & Dependencies` (SRP/OCP/DIP/SoC) | `Reuse & Structure` (DRY/Composition) | `Simplicity & Scope` (KISS/YAGNI) | `Runtime & Feedback` (Fail Fast/Measure First).
- **Counter-pressures:** confirm DRY isn't merging independently evolving code, OCP/DIP isn't adding single-implementation interfaces, and SRP isn't creating pass-through fragments.
- **Smallest technique & verification:** pick the least invasive move from [references/fowler-catalog.md](./references/fowler-catalog.md).

## Step 2: Execute in Small Steps

For each step:
1. Apply one structural change (use IDE/AST tools for mechanical renames when available).
2. Compile and run the full relevant test suite. If a distant test breaks, verify whether it tested implementation internals before adjusting anything.
3. Commit cleanly (`refactor: <technique> <target>`).

## Step 3: Verify & Clean Up

1. Run full tests, typecheck, and lint; for performance claims, re-run the same workload against the baseline.
2. Check fail-fast semantics: preserve error codes, retry, transaction, and cleanup behavior.
3. Delete dead code, stale comments made obvious by clearer names, and any single-use speculative seams.
4. Self-review the diff to confirm zero unintended behavior changes.
