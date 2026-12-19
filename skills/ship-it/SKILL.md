---
name: ship-it
description: "Stage-gated delivery after review: commit, push, create/update PR or MR, verify CI, merge, summarize, and close Issues as explicitly requested. Supports GitHub, GitLab, and Local. Triggers on: /ship-it, ship-it, 提交代码, 创建PR, 合入, 关闭issue."
user-invocable: true
---

# ship-it — Stage-Gated Delivery

Complete only the delivery stages the user actually requested. Treat remote operations, merges, Issue comments, and closure as separate stages.

## Step 1: Determine the Authorized Endpoint

Read `docs/agents/workflow.md` for tracker, host, default branch, and `delivery.auto_merge` / `delivery.auto_close`. If the contract is absent, inspect `git remote get-url origin` (`github.com` → `gh`; `gitlab*` → `glab`) and confirm CLI auth (`gh auth status` / `glab auth status`) only when a remote stage is authorized.

| Request or flag | Authorized endpoint |
|---|---|
| `--commit`, 提交代码 | Scoped commit on feature branch |
| `--push`, 推送到远程 | Commit if needed, push branch |
| `--pr`, 创建 PR/MR | Commit/push if needed, create or update PR/MR, stop before merge |
| `--merge`, 合并这个 PR/MR | Merge after checks, stop before Issue summary/close unless requested |
| `--close`, 关闭 Issue | Post summary and close/update Issues after merge/delivery |
| `--all`, “完成交付并关闭 Issue” | Run all applicable stages through merge and close |

For bare `/ship-it`, report readiness and use only configured delivery permissions. With both defaults false, stop before writes. `--close` alone requires existing delivery evidence and skips commit, push, PR creation, and merge. For natural language, infer the furthest explicitly authorized stage. “创建 PR” stops at PR creation. Explicit merge/close instructions override the conservative `delivery.auto_merge: false` / `auto_close: false` defaults for that run; configuration never expands a narrower request. Local tracker never uses push, pull, or PR/MR commands.

## Step 2: Preconditions & Idempotency

1. Inspect `git status`, current branch, `git diff --stat`, and, only for authorized remote stages, existing PR/MR state (`gh pr list --head <branch> --state open` or `glab mr list --source-branch <branch> --state opened`).
2. Require a current independent review verdict for the exact code being shipped. Use review identity from the active session, `loop-it`/`graph` state, or a review artifact. If it is unavailable or worktree/`HEAD` changed after review, run `/review-it` again or stop with `BLOCKED: stale review`.
3. Require all configured checks to be green. Never push or merge from `<default_branch>`; commit work belongs on a scoped feature branch.
4. Reuse an existing PR/MR for the branch instead of creating duplicates. Update its body/description when needed.

## Step 3: Commit & Push

1. Skip commit when already clean. Stop if unrelated changes are staged. Stage only files belonging to the Issue/feature (`git add <paths>`). Do not sweep unrelated dirty files into the commit.
2. Commit with a concise message referencing the Issue, for example `<summary> (#42)`. If the user only requested commit, stop here. Before any further stage, rerun checks and independent review on the resulting commit if its SHA or snapshot changed.
3. Push with `git push -u origin <branch>` when push is authorized. Never force-push.

## Step 4: Create or Update PR/MR

Use the configured forge and [references/forge-commands.md](./references/forge-commands.md). Draft the body with:

- **Summary:** 2–4 crisp bullets and `Refs #<N>`. Use `Closes #<N>` only for explicitly authorized closure.
- **Evidence:** exact verification/review results for the current SHA, linking `tasks/verification/*.json` or command output when available.
- **Merge Danger** for non-trivial changes: Door (`Two-way` vs `One-way`) and Blast Radius (`Isolated` / `Module` / `Cross-service` / `Public API`).
- **Test plan:** commands actually executed.

Omit empty optional sections. If the user asked only for a PR/MR, return its URL and stop.

## Step 5: Verify CI & Merge

1. Wait for checks (`gh pr checks` / `glab mr view`). On failure, inspect logs, fix in a fresh implementation context, commit, update review if code changed, and push. Never merge red checks.
2. **Confirmation gate:** unless the current command explicitly requests that exact downstream action, stop after reporting the PR/MR URL, CI status, and Merge Danger. Always pause for explicit confirmation before merging or publicly commenting on a `One-way` change.
3. Merge only when authorized by the requested endpoint (`--merge`, `--all`, or explicit merge/ship language), review is current for the latest SHA, and CI passes:
   - GitHub: `gh pr merge --squash --delete-branch` (or the repository's configured strategy).
   - GitLab: `glab mr merge --squash --remove-source-branch --yes`.
4. If merge is not requested, report the green PR/MR URL and leave it open.

## Step 6: Summarize & Close

Only when closure or public summary is explicitly requested or authorized by `delivery.auto_close`:

1. Check for an existing summary for the same delivery SHA. Reuse it or post one concise summary per Issue with core changes, design decisions, deviations/tradeoffs, open questions, PR/MR ID, and merge/commit SHA.
2. Confirm delivery and passing checks before closing. Close each Issue that is not already closed, or set the Local Issue frontmatter to `status: shipped` and fill `## Summary`.
3. Finish with the default branch updated only for remote/local workflows that actually merged: switch back and pull only when a remote exists and pull is applicable.

## Local Tracker Delivery (`tracker.type: local`)

- `--commit`: commit on the feature branch and stop.
- `--push` / `--pr`: report not applicable for Local; do not run remote commands.
- `--merge` / `--all`: verify `HEAD` matches the latest review, switch to `<default_branch>`, merge the feature branch locally, rerun configured checks, and report the merge SHA.
- `--close` / `--all`: set each completed Issue's `status` to `shipped` and fill `## Summary`. Never invent remote PR links or run `git pull` when no remote exists.

## Delivery Report

Report the exact completed stages, branch, commit/merge SHA, PR/MR URL if any, check results, review identity, and every Issue left open/blocked. Stop at the authorized endpoint rather than continuing opportunistically.
