---
name: ship-it
description: "Stage-gated delivery after review: commit, push, create or reuse PR or MR, verify CI, merge, summarize, and close Issues as explicitly requested. Supports GitHub, GitLab, and Local. Triggers on: /ship-it, ship-it, 提交代码, 创建PR, 合入, 关闭issue."
user-invocable: true
---

# ship-it — Stage-Gated Delivery

Complete only the delivery stages the user actually requested. Treat remote operations, merges, Issue comments, and closure as separate stages.

## Resolve authority before any write

Read tracker, default branch, checks and delivery defaults from `docs/agents/workflow.md`. For a missing contract, inspect origin and repository conventions. Resolve explicit actions from the current request. Run `python3 "$SKILL_DIR/scripts/delivery.py" --tracker <github|gitlab|local> <flags>` and execute only returned actions in order. `SKILL_DIR` is the installed skill folder. Stop on any helper error.

| Flag | Only authorized action |
|---|---|
| `--commit` | Commit the reviewed index |
| `--push` | Push existing commits |
| `--pr` | Create or reuse a PR/MR for an already published branch |
| `--merge` | Merge a reviewed PR/MR or Local branch |
| `--comment` | Post or update a summary |
| `--close` | Close a delivered Issue |
| `--delete-branch` | Remove only the specified merged branch at the requested location |
| `--all` | All applicable actions except branch deletion |

Combine flags for multiple actions. Report missing prerequisites instead of inferring additional writes. Pass `--auto-merge` or `--auto-close` only for contract booleans set to true. They apply solely to bare `/ship-it` on existing work. With no permissions report readiness. For One-way changes pass `--one-way`. Before merge or public comment explain impact and obtain fresh explicit confirmation for each such action on this SHA before using `--confirmed`. Defaults and `--all` cannot supply confirmation.

## Check scope and identity

- Inspect branch, `git status`, `git diff --cached` and `git diff` separately. Refuse unrelated staged work. Never commit or push from the default branch. Require current independent CLEAN review and green configured checks for the exact candidate. Block if reviewer unavailable or identity stale.
- When reusing verification records, run `python3 "$SKILL_DIR/scripts/evidence.py" <record.json> --require <id>` from the tested repo root. Repeat `--require` for every expected check from the contract and acceptance criteria. Reject nonzero exits and rerun missing checks. Never derive the required set from the record itself.
- Verify forge auth and branch/target identity only for authorized remote actions. For Local, skip every remote command, including pull, push and PR/MR creation.

## Commit and push

1. Preserve a nonempty index exactly, including partial staging. Never restage a partially staged file. If the index is empty, stage only authorized hunks or explicitly approved whole files. Avoid `git add -A`, `git commit -a` and path arguments to commit. Skip an empty commit.
2. Save `python3 "$SKILL_DIR/scripts/review_scope.py"` output outside the repository. It records `git write-tree` as `index_tree`. Review and test that tree. If unstaged or untracked edits exist, export the index into a fresh temporary directory with `git checkout-index --all --prefix=<absolute-dir>/` and test there. Block if isolation is unavailable. Bind independent review to the candidate tree and parent SHA.
3. Run `python3 "$SKILL_DIR/scripts/review_scope.py" --check <manifest>` immediately before `git commit -m <message>`, then `python3 "$SKILL_DIR/scripts/review_scope.py" --check-commit <manifest>` to compare `HEAD^{tree}` and parent. On hook drift preserve the commit, report the mismatch and stop downstream work until reverified and independently reviewed. Never reset the user's index or discard remaining edits.
4. Before remote writes require a clean checkout and current review and checks for the resulting HEAD. Push only with `push` via `git push -u origin <branch>`. Never force push.

## PR, merge and Issue actions

Use [forge commands](./references/forge-commands.md) one action at a time. Check remote head against the reviewed SHA immediately before each write.

- **create_pr** — Look up the same source and target first. Pass `--pr-exists` on a match and reuse its URL. Include summary, `Refs #N`, current evidence, test plan, Door (One-way or Two-way) and blast radius. Avoid auto-close keywords. Stop if only PR creation was requested.
- **merge** — Require green CI and current review on that exact head. Stop on failure without pushing fixes. For Local, switch from the clean integration branch to the default branch and merge the reviewed SHA. Verify the result and rerun checks after merging. Record delivery SHA. Keep source branches.
- **comment** — Deduplicate by Issue and SHA. Summarize changes, tradeoffs, evidence and outstanding questions. For Local edit only the summary.
- **close_issue** — Verify delivery on the target branch and green checks. Skip closed Issues. For Local set `status: shipped` only. Never imply a summary write.
- **delete_branch** — Verify merged identity and clean worktrees before the separately authorized deletion. Never delete failed or unmerged work.

## Delivery Report

Report the exact completed stages, branch, commit/merge SHA, PR/MR URL if any, check results, review identity, and every Issue left open/blocked. Stop at the authorized endpoint rather than continuing opportunistically.
