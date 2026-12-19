---
name: implement-it
description: "Implement a single Issue, SPEC, or feature end-to-end with seam-first vertical TDD, build/lint/test evidence, optional independent review, and a worker mode for loop-it/graph. Triggers on: /implement-it, implement-it, implement issue, implement spec, 实现issue, 实现需求."
user-invocable: true
---

# implement-it — Seam-First Vertical Implementation

Deliver one Issue or focused SPEC cleanly. Use **standalone mode** by default. When an orchestrator passes `--worker`, implement inside the assigned branch/worktree and return a structured result for integration.

## Step 1: Load Context & Settle Data Shapes

1. Read `docs/agents/workflow.md` frontmatter and sections, `GLOSSARY.md`, and `docs/adr/` if present.
2. Fetch the target Issue/SPEC (`gh issue view`, `glab issue view`, tracker API, local file, or `tasks/prd-*.md` / `tasks/spec-*.md`). Capture requirement IDs and acceptance criteria.
3. Inspect `git status --porcelain=v1` and branch. In worker mode, stay inside the assigned worktree/branch and do not switch branches. In standalone mode, create or use a scoped feature branch; never implement directly on the default branch.
4. Record a baseline when the suite may already be red: reuse a recorded baseline, or run the configured checks once before editing. Do not report pre-existing failures as regressions or ignore new failures.
5. Explore affected modules and identify:
   - **Core data shapes & invariants** (encode domain rules in types/state machines; guard invalid states at system boundaries).
   - **Test seams** (public interfaces where behavior is observable without mocking internals). If the seam is unclear, confirm it before writing tests.

## Step 2: Vertical TDD Loop (Red → Green)

Work one acceptance criterion at a time in vertical slices — never write all tests upfront against imagined shapes:
1. **Red:** write one behavioral test at the seam for the next criterion (or a minimal repro script if no test harness fits) and **watch it fail** for the right reason.
2. **Green:** write the minimal production code to pass that test without speculative abstractions or dead config knobs.
3. **Property-based tests (conditional):** add focused, fixed-seed property/fuzz tests **only** when the slice has real invariants (e.g. parser/codec round-trip, idempotency, state-machine invariants, conservation/monotonicity in pure logic) and the repo already has a PBT library or native fuzz/quick support. Do not force PBT on plain CRUD/IO glue, do not add new dependencies just for PBT, and never restate implementation logic as a property.
4. **Anti-patterns to reject:**
   - Tests that mock internal collaborators or reach into private state.
   - Tautological assertions that recompute expected values with the implementation's own logic (derive expectations from the spec/worked examples).
   - Drive-by refactors outside the Issue unless the refactor is an explicit prerequisite and stays behavior-preserving.

## Step 3: Verification & Evidence

Run the checks appropriate to the mode and capture exact commands, exit codes, and concise output:

- **Standalone:** run every non-`none` command configured in `docs/agents/workflow.md` (`build`, `typecheck`, `lint`, `test`), plus a real browser/CLI/API check for user-facing changes.
- **Worker:** run targeted tests and every check requested by the orchestrator. The orchestrator must still run full integration checks after merging.
- Separate baseline failures from regressions. A new failure blocks completion.
- Keep pre-commit results as baseline evidence. When acceptance IDs exist, rerun relevant checks on the clean commit in Step 4 and write `tasks/verification/<slug>.json` using the `verify-it` format. Use an ignored output path or an external run directory and return the actual path. Never relabel a dirty run as proof of the commit.
- Never report “should pass” without command output. If a required runtime is unavailable, report it as `blocked` with the exact missing prerequisite.

## Step 4: Commit & Handoff

1. Ensure only files belonging to this Issue are changed. Commit them on the scoped branch with a message referencing the Issue; do not push, create a PR/MR, merge, or ship from this skill.
2. Record the commit SHA and verify `git status --porcelain=v1` is clean.
3. **Worker mode (`--worker`):** stop here. Do not invoke an independent reviewer; the orchestrator owns review and integration. Return:
   ```json
   {"version":1,"result":"PASS","branch":"feat/login","head_sha":"<full SHA>",
    "changed":["login.py"],"checks":[{"command":"pytest","exit_code":0,"observed":"3 passed"}],
    "baseline_failures":[],"new_work":[],"blocker":null}
   ```
   Use string lists for paths, baseline failures and follow-up work. Include every command from the assignment and use `git diff --no-renames --name-only <base> HEAD` for paths. Save the record outside the checkout. Validate PASS from the assigned worktree with `python3 "$SKILL_DIR/scripts/handoff.py" <record> --branch <assigned> --base <full-base-sha> --require '<command>'` for all required commands (repeat `--require`). Return `FAIL` with a concrete blocker on error. Preserve failed work.
4. **Standalone mode:** invoke `/review-it` in a fresh review context on the committed branch diff against its base. You must not self-approve. If subagent dispatch is unavailable, report `BLOCKED: independent review` and leave the commit for human/separate review.
   - Apply accepted findings in a fresh implementation context (or a new pass after clearing the prior review context), commit, re-run affected checks, and re-review. Stop after `review.max_rounds` and report remaining blockers.
   - Only report completion when the independent review is `CLEAN` for the current HEAD and all configured checks are green. Never push or ship unless `/ship-it` is requested separately.
