# `.graph_state` Schema & Recovery

Keep `.graph_state`, `graph.html`, and `.graph-worktrees/` out of Git. Update the state file after every transition and re-render `graph.html`.

## Version 2 Schema

```json
{
  "version": 2,
  "task": "OAuth login",
  "repo": "owner/repo",
  "started_at": "2026-06-09T10:00:00Z",
  "updated_at": "2026-06-09T10:30:00Z",
  "default_branch": "main",
  "integration": {
    "branch": "feat/oauth-login",
    "base_sha": "1111111",
    "head_sha": "2222222",
    "reviewed_sha": "2222222",
    "review_verdict": "CLEAN",
    "independent": true,
    "checks": "passed"
  },
  "current_wave": 1,
  "waves": [["login/01"]],
  "nodes": {
    "login/01": {
      "title": "Provider interface",
      "status": "integrated",
      "phase": "integrate",
      "hard_deps": [],
      "soft_order": [],
      "branch": "feat/node-login-01-provider",
      "worktree": "../.graph-worktrees/node-login-01",
      "base_sha": "1111111",
      "head_sha": "aaaaaaa",
      "integrated_sha": "2222222",
      "attempts": 1,
      "error_class": null,
      "error": null
    }
  },
  "reviews": [
    {
      "wave": 0,
      "base_sha": "1111111",
      "reviewed_sha": "2222222",
      "verdict": "CLEAN"
    }
  ]
}
```

## Status Model

- `pending`: eligible only when every hard dependency is `integrated` or `shipped`.
- `blocked`: missing, unsatisfied, or cyclic hard dependency.
- `in_progress`: worktree created or worker running.
- `approved`: the node's integrated contribution passed independent review for the current `reviewed_sha`.
- `integrated`: included in a wave whose full checks and independent review passed for the recorded integration SHA.
- `shipped`: delivered to the default branch and Issue closed/updated.
- `failed`: worker, merge, integration check, or review failed; preserve branch and worktree.
- `skipped`: explicitly excluded.

`reviewed_sha` at the integration level must equal the current integration `HEAD` before shipping. Soft scheduling hints never produce `blocked`.

## Migration and resume

Treat unversioned legacy graphs and v1 as input only. Back up the original. Keep `waves`, branch names, attempts and errors. Convert `nodes[id].deps` to `hard_deps` after checking each link against the tracker. Use `soft_order: []` for unknown hints. Qualify Local IDs in keys, edges and waves. Resolve ambiguous IDs before writing.

Legacy `merged` only proves a merge was attempted. Confirm the node commit is an ancestor of the integration tip, rerun checks and obtain independent review before recording `integrated`. Recover missing SHAs from Git and the original plan. Stop on ambiguity, invalid state or a newer version. Use full SHAs in actual checkpoints.

Save `wave_base_sha` and a list of merged node IDs and SHAs after each merge. On resume compare the recorded tip, worktrees and refs. Continue from the unfinished phase, including checks or review for already merged nodes. Replan only the unfinished waves. Write the new state by atomic rename.

## Failure Recovery

| Failure | State action | Recovery |
|---|---|---|
| Worker fails | Node `failed`, error class recorded | Fix on preserved node worktree/branch and retry |
| Merge conflict | Abort merge; node `failed` (`merge_conflict`) | Rebase/repair on node branch, re-verify, re-add node |
| Integration checks fail | Preserve failing tip on recovery branch, restore integration to `wave_base_sha`, mark wave nodes `failed` | Fix on node/recovery branch, create a new wave |
| Review finds issues | Keep integration pinned, apply fixes in a fresh context, rerun checks, re-review | Max `review.max_rounds`; then rollback as above |
| Review unavailable | Stop before advancing wave; preserve branches | Run independent review in a fresh context |
| Resume mismatch | Compare recorded SHAs with Git refs and worktrees | Report discrepancy; never overwrite state or reset dirty worktrees |

Never force-push. Never remove a failed worktree automatically. Never overwrite invalid JSON.

## Shared v2 validation

Use `nodes` for graph and `issues` for loop. Set `tracker.type` to `local` for namespaced IDs. Record `default_branch`, `integration.branch`, `base_sha`, `head_sha`, `reviewed_sha`, `review_verdict: CLEAN`, `independent: true` and `checks` (passed only after full verification). Use full commit IDs. Upgrade incomplete checkpoints from Git and fresh review before scheduling. Only pending or blocked plans can be previewed before initialization.

Keep an absolute worker `worktree`, `branch`, `base_sha` and `head_sha`. Record phase `prepare`, `implement`, `review`, `integrate` or `verify`. Use a separate worker worktree so integration remains checked out. Before merging persist the approved worker SHA or graph worker result. If the worker tip already reached integration, resume verification without another merge. Preserve unexpected tips and dirty trees. Clear stale approval whenever HEAD changes. For graph approval record the worker head in `reviewed_sha` with `review_verdict: CLEAN` only after integrated review covers it. Record the reviewed integration tip separately.

Completed nodes need `hard_deps`, `head_sha` and `integrated_sha`. For `shipped`, verify `delivery_sha` against the updated local default branch. Squash delivery also needs `squash_source_sha` with the delivered tree. Stop for reconciliation if concurrent target changes prevent this proof. Never mark an open Issue closed solely because its code merged.
