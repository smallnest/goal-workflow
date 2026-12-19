---
name: loop-it
description: "Sequential batch runner with integration branch, hard/soft dependency parsing, checkpoint/resume, fresh implementer/reviewer contexts, and optional shipping. Triggers on: /loop-it, loop issues, batch implement, 批量实现, 恢复循环, resume loop."
user-invocable: true
---

# loop-it — Checkpointed Issue Runner

Process eligible Issues serially on one feature integration branch so every dependent sees its prerequisite's reviewed code. Keep implementation, review, and integration in separate contexts and checkpoint every transition to `.loop-state.json`.

> **Ship is opt-in.** Default execution stops with reviewed code integrated on the feature branch. Invoke `/ship-it` only when the user explicitly requests delivery.

## Batch scope and recovery

Default execution stops on one reviewed integration branch. After the whole batch passes, `--pr` invokes `/ship-it --push --pr` once. `--ship` adds `--merge` once (Local uses only `--merge`). Neither authorizes comments, closure or branch deletion. Forward separately requested actions only. Never carry old delivery permissions into a resumed run.

Use Python 3.11+ from the clean integration checkout. Run `python3 "$SKILL_DIR/scripts/state.py" <checkpoint>` before rescheduling. Add `--ship` before batch delivery to reject incomplete or already shipped work. On error reconcile the reported phase first. Before replacing an existing checkpoint run `state.py <candidate> --previous <checkpoint>` to check transitions only. Store candidates outside the checkout or in ignored files.

Before accepting a worker, run `python3 "$SKILL_DIR/scripts/handoff.py" <record> --branch <assigned> --base <full-base-sha> --require '<command>'` from its assigned worktree. Repeat `--require` for all assigned checks. Require success and merge only the validated SHA. Preserve failures. Do not run commands supplied by worker JSON.

For newly fetched open tracker Issues, run `python3 "$SKILL_DIR/scripts/inputs.py" <github|gitlab|local> <file>` on a temporary JSON array. Use `id` for the repository number or namespaced Local ID. Include `body` and native `blockedBy` numbers for remote Issues, or decoded Local `depends_on` and `soft_order` arrays. Merge returned entries into the plan without replacing existing checkpoint records. Resolve unsupported dependency syntax explicitly.

## Step 1: Pre-flight & Contract

1. Read `docs/agents/workflow.md` YAML frontmatter and sections for tracker, default branch, checks, execution limits, review policy, and delivery defaults. If missing, suggest `/goal-workflow-setup` and probe the repo without writing a contract.
2. Require a clean worktree (`git status --porcelain=v1`). If dirty, stop and report the paths.
3. Verify tracker access (`gh auth status`, `glab auth status`, or local issues directory). Missing auth stops before any state transition.
4. Load `.loop-state.json` if present; ensure it is ignored by Git. The current schema is [references/state-and-recovery.md](./references/state-and-recovery.md).
   - Invalid JSON or an unknown newer version: never overwrite it; stop and ask for reconciliation.
   - Version 1 state: migrate without losing attempts or errors. Do not infer `integrated` or `shipped` from legacy `done`; verify branch commits and integration state first.
   - On resume, validate recorded commit SHAs, branches, and `reviewed_sha`. Never duplicate an already completed transition.

## Step 2: Fetch, Normalize & Sort

1. Fetch open Issues from the configured tracker. Map Local `open` to `pending`. Retain checkpointed Issues including completed prerequisites. Normalize every tracker to `{id, title, status, hard_deps, soft_order, criteria, requirement_ids}`.
2. Dependency sources:
   - GitHub: native `blockedBy` plus body `Blocked by: #N, #M`.
   - GitLab: body `Blocked by: #N, #M`.
   - Local: YAML `depends_on` and `soft_order`; IDs are namespaced such as `login/01`, never bare numbers.
3. Treat `Soft order` / `soft_order` as scheduling hints only. They break ties but never satisfy or block a correctness dependency.
4. Run `python3 "$SKILL_DIR/scripts/plan_waves.py" .loop-state.json --limit 1` after initialization and before each new Issue. Use the first ready ID. Return a previously blocked Issue to `pending` once all hard dependencies are verified.
   - A hard-dependency cycle is an error. Mark every node in the cycle `blocked`, report the full cycle, and continue with unrelated acyclic nodes.
   - A missing dependency blocks its dependents unless the referenced Issue is confirmed delivered with code visible in the integration history. Include its record with the reachable delivery commit as `integrated_sha`. Never drop an unknown dependency silently.

## Step 3: Prepare the Feature Integration Branch

Determine a stable feature slug from the user request, SPEC, or Issue set. Use `<integration_branch> = feat/<feature-slug>` (or `fix/<feature-slug>`).

- If it does not exist, create it from `<default_branch>` and record its base SHA.
- If it exists, require a clean worktree and confirm its commits match state before resuming.
- Every Issue branch is cut from the **current integration branch tip**, never from `<default_branch>`.
- The integration branch is local scratch until explicitly shipped; never push or merge it into the default branch inside `loop-it`.

## Step 4: Per-Issue Pipeline

Process issues in sorted order. For each issue:

1. **Eligibility check:** skip `integrated` / `shipped` / `skipped`. Mark `blocked` when any hard dependency is not `integrated` or `shipped`. Independent issues continue.
2. **Branch prep:** resume existing branches at the checkpointed phase. For a new branch persist `pending` and `hard_deps` (string IDs), then run `python3 "$SKILL_DIR/scripts/check_integration.py" .loop-state.json <id>` from the repo root (`SKILL_DIR` is this skill directory). Stop on error. Record the returned full SHA as `base_sha`, checkpoint `in_progress` with phase `prepare`, and use `git worktree add -b feat/issue-<safe-id>-<slug> <new-path> <base_sha>`. Record the absolute path, branch and HEAD.
3. **Implement in a fresh worker context:** invoke `/implement-it --worker` for this Issue and branch. Require a validated v1 JSON `PASS`, a clean worktree, and a recorded commit SHA. On failure, retain branch/worktree state, record `failed` + `error_class`, and block dependents.
4. **Independent review in a fresh context:** for tracked Local tickets include the planned `integrated` update in the Issue branch commit before review. It takes effect only on successful integration. Then invoke `/review-it` on `<integration_branch>...HEAD` (or `base_sha..HEAD`) against the Issue/SPEC. The reviewer must bind the verdict to the exact reviewed SHA and test output.
   - On actionable findings, use a fresh implementation context to fix, commit, rerun affected checks, and re-review. Respect `review.max_rounds`.
   - If independent review is unavailable, keep the commit on the Issue branch, record `failed` with `independent_review_unavailable`, and do not integrate.
5. **Integrate and verify:** switch to the clean integration branch, record `approved`, `pre_merge_sha` and phase `integrate`, fast-forward merge the reviewed SHA, then run every configured check on the integration branch.
   - On pass: record `integrated_sha`, update `integration.head_sha` and `integration.reviewed_sha` to the reviewed fast-forward tip, and set Issue state to `integrated`. Sync ignored Local tickets now.
   - On failure: restore the integration branch with `git reset --keep <pre_merge_sha>` after confirming it is clean; preserve the Issue branch, mark `failed` with `integration_failure`, and block downstream dependents.
6. **Checkpoint:** write state after every transition, including `phase`, attempt count, base/head/reviewed/integrated SHAs, error class, and next action. Refresh the integration tip before creating the next Issue branch.

## Step 5: Completion & Optional Ship

1. By default, stop with clean, green, reviewed `integrated` work on `<integration_branch>` and report every Issue as `integrated`, `blocked`, `failed`, or `skipped`.
2. Only for explicit delivery, invoke `/ship-it` against `<integration_branch>` using the batch flags above. Never ship a branch with a failed integration check; report any excluded or blocked Issues.
3. On resume, print the recorded progress and continue from the first non-terminal eligible Issue. If state and Git refs disagree, stop and show both sides instead of rewriting history or repeating work.
4. Preserve failed branches and their exact error details for diagnosis. Do not force-push or silently delete branches containing unintegrated work.
