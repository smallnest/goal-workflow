---
name: ship-it
description: "Commit scoped changes, push branch, create PR/MR (Summary, Evidence, Merge Danger, Closes #N), verify checks, merge, post concise Issue summary, and close Issue across GitHub (gh), GitLab (glab, incl. self-hosted), or Local tracker. Triggers on: /ship-it, ship-it, 提交代码, commit and merge, 创建PR, 合入, 关闭issue."
user-invocable: true
---

# ship-it — Ship, Merge, and Close

Standard closeout once implementation and `/review-it` are clean.

## Step 1: Detect Contract & Forge

Read `docs/agents/workflow.md` for `tracker` (`github` / `gitlab` / `local`), `host`, and `default_branch`. If absent, inspect `git remote get-url origin` (`github.com` → `gh`; `gitlab*` → `glab`; ask if ambiguous) and confirm CLI auth (`gh auth status` / `glab auth status`).

Exact CLI commands and full examples: see [references/forge-commands.md](./references/forge-commands.md).

## Step 2: Commit & Push Scoped Changes

1. Inspect `git status` and `git diff --stat HEAD`. Stage **only** files belonging to this Issue (`git add <paths>`).
2. Ensure you are on a feature branch (`feat/issue-<N>-<slug>` or `fix/issue-<N>-<slug>`), never pushing directly to `<default_branch>`.
3. Commit referencing the Issue (`<brief summary> (#<N>)`) and push (`git push -u origin <branch>`).

## Step 3: Create PR / MR

Draft a concise PR/MR body (skip empty optional sections rather than padding):
- **`## Summary`**: 2–4 crisp bullets or smallest visual (file tree, call tree, pseudocode, or Mermaid) — no fluff. Include `Closes #<N>`.
- **`## Evidence`** *(for behavior changes / bug fixes)*: **Before** (failing test/error/screenshot) → **After** (passing output/screenshot).
- **`## Merge Danger`** *(for non-trivial changes)*: **Door** (`Two-way` reversible vs `One-way` migration/breaking API) + **Blast Radius** (`Isolated` / `Module` / `Cross-service` / `Public API`).
- **`## Test plan`**: real checks verified.

## Step 4: Verify Checks & Merge

1. Check CI status (`gh pr checks` / `glab mr view` pipeline). On failure, inspect logs, fix locally, push, and re-verify. On conflict, rebase onto `origin/<default_branch>` and retest.
2. **Confirmation gate:** unless the user explicitly requested end-to-end auto-merge in the current command (e.g., *"commit and merge"* or `/loop-it --ship`), show the PR/MR URL, CI status, and `Merge Danger` assessment and wait for confirmation before merging or posting public Issue comments (always pause for confirmation on `One-way` changes).
3. Merge with squash and branch cleanup (`gh pr merge --squash --delete-branch` or `glab mr merge --squash --remove-source-branch --yes`).
   *(For `local` tracker: merge/fast-forward to `<default_branch>` locally.)*

## Step 5: Post Issue Summary & Clean Up

1. Post one concise summary comment on the Issue (always, even if `Closes #<N>` auto-closed it):
   - **Core changes** (3–5 bullets)
   - **Design Decisions** / **Deviations** / **Tradeoffs** / **Open Questions** (`None` where inapplicable)
   - PR/MR `#<id>` + commit SHA
2. If the Issue did not auto-close (or for `local` tracker, mark `## Status: done` in the `.md` file), close it explicitly.
3. Return cleanly to `<default_branch>` (`git checkout <default_branch> && git pull`).
