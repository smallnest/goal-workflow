---
name: loop-it
description: "Sequential batch runner with checkpoint/resume: fetch open Issues (GitHub, GitLab, or Local markdown), sort topologically, implement each via a fresh subagent (/implement-it), verify with a separate fresh reviewer subagent (/review-it), commit on feature branch, and optionally /ship-it when explicitly requested. Triggers on: /loop-it, loop issues, batch implement, 批量实现, 恢复循环, resume loop."
user-invocable: true
---

# loop-it — Fresh-Context Checkpointed Issue Loop

Process open Issues sequentially in dependency order, keeping implementation and review strictly isolated in fresh subagent contexts and checkpointing every transition to `.loop-state.json`.

> **Ship is opt-in.** By default, stop at a reviewed commit on each issue's feature branch (`status: "done"`). Only invoke `/ship-it` (`status: "shipped"`) when the user explicitly asks to ship/PR/merge/close.

## Step 1: Pre-flight & Contract

1. Read `docs/agents/workflow.md` for `tracker` (`github` / `gitlab` / `local`), `default_branch`, and verification commands. If absent, detect from `git remote get-url origin` and suggest `/goal-workflow-setup`.
2. Check environment:
   - `git rev-parse --is-inside-work-tree` and `git status --porcelain` (dirty → offer stash / abort / continue, default abort).
   - Confirm current branch is `<default_branch>` (offer switch & pull if not).
   - Verify tracker auth (`gh auth status`, `glab auth status`, or `.goal-workflow/issues/` exists) and remote reachability (skip remote check for `local`).
   - Check `.loop-state.json` (ensure `.gitignore` includes it; if corrupted JSON, never auto-overwrite — ask user to reset or abort).

## Step 2: Fetch Issues & Topological Sort

Fetch open issues from the configured tracker (`gh issue list`, `glab issue list`, or `.goal-workflow/issues/`).

Parse dependencies from **both** native blocker fields (`blockedBy` on GitHub) **and** body lines matching:
- `Blocked by: #3, #5`
- `Dependencies: #3, #5` / `Depends on: #3` / `requires #3`

Sort topologically (lowest ID breaks ties; on cycle, warn and break by lowest ID). If resuming from `.loop-state.json`, skip `done` / `shipped` / `skipped` issues and ask whether to retry or skip `failed` issues.

## Step 3: Per-Issue Isolated Pipeline

For each issue in topological order:

1. **Branch prep:** `git checkout <default_branch>` (pull if remote exists) → `git checkout -b feat/issue-<N>-<slug>` (or `fix/...`).
2. **Skip / block check:**
   - Skip (`skipped`) if labeled `wontfix`/`question`/`duplicate`, doc-only without action, or already implemented.
   - Block (`blocked`) if any dependency is not `done` or `shipped` (or closed on tracker).
3. **Implement (fresh subagent):** spawn a **fresh subagent** whose brief points to the issue ID/file, `docs/agents/workflow.md`, and any referenced `tasks/prd-*.md` / `tasks/spec-*.md`, instructing it to follow `/implement-it` inside branch `feat/issue-<N>-<slug>` without asking the human blocking questions. Checkpoint `phase: "implement_done"`.
4. **Review (separate fresh subagent):** spawn a **different fresh subagent** (never the implementer) to run `/review-it` against `<default_branch>...HEAD`. On actionable findings, fix via a fresh subagent and re-review (max 2 rounds).
5. **Commit & optional ship:** ensure changes are committed referencing `#<N>` and record commit SHA (`status: "done"`). If user explicitly requested shipping, run `/ship-it` (`status: "shipped"`).
6. **Cleanup & checkpoint:** return to `<default_branch>`. Keep `done` and `failed` local branches; delete local branch only when `shipped`. Write `.loop-state.json` and print progress (`N/M`, done/shipped/skipped/blocked/failed).

Schema and error recovery table: see [references/state-and-recovery.md](./references/state-and-recovery.md).
