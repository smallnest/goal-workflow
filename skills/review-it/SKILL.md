---
name: review-it
description: "Independent code review gate: parallel Two-Axis review (Standards vs Spec) in fresh subagents, concurrent test + static verifier execution, optional Adversarial Proof-by-Run (--adversarial), and optional --strict formal acceptance gate. Triggers on: /review-it, code review, autoreview, 对抗审查, 双轴审查."
user-invocable: true
---

# review-it — Independent Review & Proof Gate

Run an independent review before committing or shipping.

## Non-Negotiable Rules

1. **Independent reviewer gate:** the agent/context that wrote the code MUST NOT self-approve it. Spawn fresh review subagent(s) with no shared implementation history. If subagent dispatch is unavailable, report `BLOCKED: independent review` — never treat self-review or green tests as an independent sign-off.
2. **Evidence over opinion:** verify every finding against real code paths and dependency types; reject speculative edge cases and over-engineered rewrites.
3. **Fix & re-verify:** if review edits code, re-run focused tests and static checks, then re-review until clean. Do not push unless requested.

## Step 1: Pin Target & Sources

1. Read `docs/agents/workflow.md` (default branch, verification commands) if present.
2. Pin the diff target:
   - Dirty tree: `git diff` + untracked new files.
   - Branch/PR: resolve `<base>` (`gh pr view` / `glab mr view` target branch, else `origin/<default_branch>`), verify `git rev-parse <base>`, and confirm `git diff <base>...HEAD` is non-empty.
3. Locate sources:
   - **Standards:** `CLAUDE.md`, `AGENTS.md`, `CODING_STANDARDS.md`, `CONTRIBUTING.md`.
   - **Spec:** linked Issue (`#N`), PR/MR body, or matching `tasks/prd-*.md` / `tasks/spec-*.md` / `.goal-workflow/issues/`.

## Step 2: Two-Axis Review (Default)

Spawn **two parallel fresh subagents** plus your repo's test & static-check commands (`test`, `lint`, `typecheck` from `docs/agents/workflow.md`):

- **Standards subagent** checks: (a) breaches of documented repo standards (cite file + rule), and (b) Fowler baseline smells (*Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest*). Repo standards always override the baseline; skip anything linters/CI enforce.
- **Spec subagent** checks the diff against the Spec/Issue: (a) missing or partial requirements, (b) unasked scope creep, (c) behavior contradicting the spec (quote spec lines). Skip with `"no spec available"` if none exists.

Report `## Standards` and `## Spec` separately — **never merge or rerank across axes**, so clean style cannot hide missing behavior (or vice versa). Default Two-Axis review stays read-only and does not author new tests; if critical invariants lack boundary or property coverage, report that gap under `## Spec`.

## Step 3: Optional Modes

- **Adversarial Proof-by-Run (`--adversarial` / *"try to break this"*):** frame intended behavior, then dispatch fresh adversary subagent(s) briefed to **break the change and prove every finding with an executed test, repro script, or command output**. When targeting contract invariants (round-trip, idempotency, state transitions, bounds), prefer temporary property-based or fuzz probes to uncover edge cases, shrink failures to a minimal deterministic counterexample, and turn confirmed bugs into ordinary deterministic regression tests on fix without adding new repo dependencies. Re-run each claimed repro yourself; drop all unproven speculation and merge shared root causes.
- **Strict Formal Gate (`--strict` / safety-critical):** read [references/formal-gate.md](./references/formal-gate.md) and attach a bidirectional traceability matrix, formal evidence verdicts, problem report disposition log, and residual risk register.

## Output

Summarize: target pinned, test/verifier command outputs, `## Standards` findings + worst item, `## Spec` findings + worst item, any dispositioned/rejected findings with reasons, and final verdict (`CLEAN` or `BLOCKED`).
