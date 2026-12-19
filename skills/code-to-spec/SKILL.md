---
name: code-to-spec
description: "Reverse-engineer a living SPEC document from an existing repository — purpose, architecture, tech stack, data models, API surface, business rules, and known gaps. Triggers on: /code-to-spec, reverse spec, document this project, 逆向规格, 生成规格文档."
user-invocable: true
---

# code-to-spec — Reverse-Engineer Project Specification

Analyze an existing codebase and produce an accurate, grounded SPEC that reflects what the code **actually** does (never trusting stale READMEs or inventing rationale).

## Step 1: Confirm Scope & Depth

Ask the user (defaulting to full repo for small/medium projects, or specific module/Overview for >500 files):
- **Scope:** Entire repo / specific module path / specific surface (API, data model, auth).
- **Depth:** `Overview` (architecture + stack) | `Standard` (default: adds contracts, data models, config) | `Deep` (adds internal flows, error handling, test gaps).
- **Mode:** Fresh baseline or incremental update of an existing `docs/SPEC.md`. For an update, compare the documented `source_commit` with `HEAD` and focus on changed modules while preserving confirmed entries.

## Step 2: Scan Ground Truth

Inspect systematically, citing only observed files and behavior:
1. **Identity & Stack:** manifests (`package.json`, `go.mod`, `pyproject.toml`, `Cargo.toml`), build/CI scripts, entry points.
2. **Architecture & Dependencies:** directory layout, module boundaries, import graph, DI/middleware/plugin wiring.
3. **API Surface & Data Model:** routes/CLI/RPC/exported APIs, validation schemas, DB schemas/migrations/ORMs, state transitions.
4. **Business Rules & Ops:** guard clauses, error codes/messages, test assertions, env/config schemas (example and schema files only; never read `.env` or secret value files), external services, CI/health checks.

*Large repos (>1,000 files):* trace from entry points through key flows rather than reading every file.

Label every material claim: **Observed** (verified in code, tests, migrations, or runtime output with a reference), **Inferred** (likely intent from surrounding code or history), or **Unknown** (not recoverable). Current behavior marked Observed is not automatically intended behavior — flag suspicious behavior as a possible defect rather than prescribing it as a requirement.

## Step 3: Author, Review, and Save

Record the analyzed commit SHAs, reviewed scope, and dirty-worktree state at the top. Use the structure and heuristics in [references/spec-template.md](./references/spec-template.md). Omit inapplicable sections and follow these rules:
- **Never invent intent:** if why something exists is unclear from code/commits/ADRs, put it under `Known Gaps & Assumptions`.
- **Describe contracts, don't paste implementations.**
- **Verify against code:** check every README/comment claim against reality.
- **Do not codify bugs as design:** mark behavior that conflicts with its own invariants, tests, or docs as `Possible defect`, not as an intended rule.

Present the draft for feedback, then save to `docs/SPEC.md` (or user-specified path).
