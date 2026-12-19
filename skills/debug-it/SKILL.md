---
name: debug-it
description: "Disciplined bug diagnosis, performance regression forensics, and root-cause fixing: build a tight red-capable feedback loop -> minimise -> rank 3-5 falsifiable hypotheses -> instrument -> attack failed premises -> fix root causes -> lock down with regression test and proof. Triggers on: /debug-it, debug this, diagnose bug, root cause, perf regression, 排查 bug, 根因定位, 诊断问题, 性能退化排查."
user-invocable: true
---

# Debug It — Disciplined Bug Diagnosis & Root-Cause Fixing

A phased debugging discipline for hard bugs, intermittent failures, and performance regressions. Skip a phase only when explicitly justified by the user or environment.

Before exploring, read `docs/agents/workflow.md`, `GLOSSARY.md`, and relevant `docs/adr/` entries if they exist so hypotheses use the codebase's real domain model and verification commands.

---

## Redact First

Never read raw `.env` files, raw secret values, or unredacted `Authorization`/`Cookie` headers into context, and never print secrets or PII in commands, logs, or artifacts:
- Reference credentials strictly via shell environment variables without echoing or expanding them into output.
- Scrub captured headers, traces, or HAR files in shell scripts (or ask the user for pre-redacted artifacts) before reading them into context, quoting only diagnostic lines.

If redacted output strips the signal needed to diagnose, tell the user explicitly instead of guessing.

---

## Phase 1: Build a Tight Red-Capable Feedback Loop

**This is the leverage point.** A fast, deterministic pass/fail command that goes red on *this exact bug* turns debugging into mechanical elimination. Do not read code to build theories before this command exists.

### Construction Ladder (try in order, cheapest first)

1. **Failing test** at the seam that reaches the bug (unit, integration, or E2E).
2. **HTTP / curl script** against a local dev server.
3. **CLI invocation** with a fixture input, diffing stdout/exit code against expected output.
4. **Headless browser script** (Playwright / CDP) driving the UI and asserting on DOM, console, or network.
5. **Replay a captured trace** (saved payload, webhook, event log, or HAR) through the target code path.
6. **Throwaway harness** spinning up the smallest isolated slice of the system with mocked external boundaries.
7. **Property / fuzz loop** running N randomized inputs when failures happen "sometimes."
8. **Bisection harness** for `git bisect run` when a bug appeared between two known commits/versions.
9. **Differential loop** comparing old vs. new versions or two configs on identical inputs.
10. **HITL bash script** (last resort when a human must click/authenticate): copy `"$SKILL_DIR/scripts/hitl-loop.template.sh"` (`SKILL_DIR` = directory of this `SKILL.md`), customize steps, and parse its `KEY=VALUE` output.

### Tighten the Loop

Treat the loop like a product:
- **Faster:** narrow scope, skip unrelated setup, cache fixtures (seconds, not minutes).
- **Sharper:** assert on the exact broken symptom, not merely "doesn't crash."
- **Deterministic:** pin clock/timezone, seed RNG, isolate temp dirs/ports, freeze network boundaries.

### Non-Deterministic / Flaky Bugs

Raise the reproduction rate before investigating: loop 100x, run concurrently, tighten timing windows, inject controlled delays/jitter. A 50% repro rate is debuggable; a 1% flake is not.

### Stop Condition

If you genuinely cannot build a loop, **stop and report what you tried**. Ask the user for:
- access to an environment that reproduces it,
- a redacted captured artifact (log dump, HAR, trace, profile), or
- permission to add temporary instrumentation.

### Gate: Ready for Phase 2

Name **one exact command** you have already executed at least once (with redacted output) that is:
- [ ] **Red-capable:** fails on the user's exact symptom.
- [ ] **Deterministic:** produces a reliable signal across runs.
- [ ] **Fast & agent-runnable:** seconds, unattended (or structured via HITL script).

---

## Phase 2: Reproduce & Minimise

1. **Confirm the right failure:** verify the loop reproduces the *user's* symptom, not an unrelated error nearby. Capture the exact error, wrong output, or baseline timing.
2. **Minimise:** remove inputs, steps, flags, and callers one at a time, re-running the loop after each cut until **every remaining element is load-bearing** (removing any one turns the loop green).

A minimal repro shrinks the hypothesis space and becomes the clean regression test in Phase 5. Do not proceed without both reproduction and minimisation.

---

## Phase 3: Hypothesise (Anti-Anchoring)

Generate **3–5 ranked, falsifiable hypotheses** before running any diagnostic probe. Generating only one hypothesis anchors you on the first plausible guess.

Each hypothesis must state a concrete prediction:
> `If <X> is the cause, then <changing/observing Y> will <make the bug disappear / produce Z>.`

If you cannot write a falsifiable prediction, sharpen or discard the hypothesis. Briefly show the ranked list to the user (they may spot an already-ruled-out path), then proceed without blocking if they are away.

---

## Phase 4: Instrument & Measure

Test one hypothesis and change one variable at a time:

1. **Debugger / REPL / inspector** first when available — one breakpoint beats ten log statements.
2. **Targeted probes** at the boundary separating competing hypotheses — never "log everything and grep."
3. **Unique debug tag:** prefix every temporary log or probe with `[DEBUG-<4hex>]` (e.g., `[DEBUG-a4f2]`) so Phase 6 cleanup is a single `grep`.
4. **Performance regression branch:** do not guess perf fixes from reading code. Establish a baseline (`performance.now()`, benchmark, CPU/heap profile, `EXPLAIN` query plan), identify what actually limits the number (CPU, I/O, lock contention, external dependency, or the test harness itself) to rule out measuring the wrong work, then bisect or measure before/after under the same workload.

---

## Iron Laws While Fixing

### 1. Attack the Premise (Two-Strike Rule)

When **2 fixes sharing one premise** fail the same verification gate: **STOP writing a third fix.**
1. Write down in one sentence the shared premise both failed attempts assumed.
2. Design a direct observation or small probe that comes out differently if that premise is false, and run it.
3. Inspect the *distribution* of failures across cases, not just the failure count.
4. If the premise is false, fix the upstream cause putting the system into the bad state instead of adding another downstream patch.

### 2. Fix Root Causes, Not Symptoms

Trace every symptom backward until the answer to *"why did this happen?"* is a wrong decision in code:
- Ask whether the state triggering the bug is **legitimate**.
  - If legitimate: handle it cleanly at the point where logic broke.
  - If illegitimate (should never exist): **do not add a defensive guard (`if (!x) return`), retry, swallowed error, or value clamp at the crash site** — that hides the bug. Find and fix what produced the illegitimate state.
- **Fix the pattern, not the instance:** search for sibling call sites with the same fault and fix them together.

---

## Phase 5: Fix + Regression Test at the Right Seam

Write the regression test **before** the fix when a real seam exists:
- **Valid seam:** exercises the actual bug pattern as callers trigger it (not an overly mocked unit test that misses multi-caller or boundary interactions).
- **Missing seam:** if the architecture blocks writing an honest regression test, document that gap explicitly as a finding instead of writing a fake test.

Execution sequence:
1. Turn the minimised repro into a failing test at the seam and **watch it fail**.
2. Apply the root-cause fix (and any sibling fixes for the same fault pattern).
3. Watch the regression test pass.
4. Re-run the **original, un-minimised** Phase 1 feedback loop and confirm it is green.

---

## Phase 6: Prove & Cleanup

Before reporting done, verify every item from real command output (never "it compiles"):
- [ ] Original Phase 1 repro passes (paste redacted before/after command & output).
- [ ] Regression test passes (or missing seam is explicitly documented).
- [ ] A ranked falsifiable hypothesis was confirmed by direct observation before changing production code.
- [ ] Zero leftover `[DEBUG-...]` probes (`git grep '\[DEBUG-'` returns nothing).
- [ ] Throwaway harnesses/files deleted (or moved to a clearly marked scratch/debug location if requested).
- [ ] Commit/PR summary states the confirmed root cause (the hypothesis that proved true) so future debuggers learn.
- [ ] **Closeout:** for non-trivial code fixes, run `/review-it`; if this belongs to a recurring bug class, run `/retro-it` to lock in structural prevention.

## Required Completion Report

Report these fields using observed command output:

1. **Symptom & minimal repro:** exact command/fixture, expected vs actual, and red result.
2. **Root-cause evidence:** the confirmed falsifiable hypothesis and the observation that proved it.
3. **Fix & regression:** what changed at the root cause, the new regression test, and its green result.
4. **Residual risk / missing seam:** any untested path, missing harness, or follow-up review.

Do not claim a root cause from correlation alone. If the feedback loop or regression seam is impossible, report the gap explicitly instead of inventing proof.
