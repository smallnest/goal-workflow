# `.loop-state.json` Schema & Recovery

Keep `.loop-state.json` in `.gitignore` at the repository root. Update it after every transition. Never silently overwrite invalid JSON.

## Version 2 Schema

Use full commit SHAs at runtime. Examples abbreviate them for readability. Write checkpoints by atomic rename. Resume the recorded phase for existing branches. If a merge completed before a crash, verify ancestry and checks before advancing the checkpoint.

```json
{
  "version": 2,
  "started_at": "2026-06-09T10:00:00Z",
  "updated_at": "2026-06-09T10:30:00Z",
  "tracker": {"type": "local", "host": null, "repo": null},
  "default_branch": "main",
  "integration": {
    "branch": "feat/login",
    "base_sha": "1111111",
    "head_sha": "aaaaaaa",
    "reviewed_sha": "aaaaaaa",
    "review_verdict": "CLEAN",
    "independent": true,
    "checks": "passed"
  },
  "issues": {
    "login/01": {
      "status": "integrated",
      "hard_deps": [],
      "soft_order": [],
      "phase": "integrate",
      "branch": "feat/issue-login-01-user",
      "base_sha": "1111111",
      "head_sha": "aaaaaaa",
      "reviewed_sha": "aaaaaaa",
      "review_verdict": "CLEAN",
      "integrated_sha": "aaaaaaa",
      "attempts": 1,
      "updated_at": "2026-06-09T10:15:00Z"
    },
    "login/02": {
      "status": "failed",
      "hard_deps": ["login/01"],
      "soft_order": [],
      "phase": "integrate",
      "branch": "feat/issue-login-02-session",
      "base_sha": "aaaaaaa",
      "head_sha": "ccccccc",
      "reviewed_sha": "ccccccc",
      "review_verdict": "CLEAN",
      "attempts": 2,
      "error_class": "integration_failure",
      "last_error": "go test ./... failed in login/session"
    }
  }
}
```

## States & Invariants

Valid Issue states: `pending | blocked | in_progress | approved | integrated | shipped | skipped | failed`.

- `approved` means independent review is `CLEAN` and `reviewed_sha == head_sha`.
- `integrated` means the reviewed branch is merged into the feature integration branch and its full checks pass.
- `shipped` means delivery to `default_branch` completed and the Issue was closed/updated.
- Any code change after review clears approval until a new review binds the new SHA.
- `blocked` records missing or unsatisfied hard dependencies. Soft scheduling hints never create `blocked`.
- On resume, compare recorded SHAs with real Git refs before continuing. A mismatch is reconciliation, not a reason to reset state.

## Error Classification & Recovery

| `error_class` | Signal | Recovery strategy | Max retries |
|---|---|---|---|
| `build_failure` | Compile / type error | Read compiler output, fix in a fresh context, rebuild | 3 |
| `test_failure` | Failing assertion / suite | Compare with baseline, fix, rerun | 3 |
| `lint_failure` | Formatter / linter error | Fix, rerun lint | 2 |
| `integration_failure` | Checks fail after merging to integration branch | Restore integration tip, preserve Issue branch, report | 1 |
| `review_changed_after_approval` | `head_sha != reviewed_sha` | Re-review current commit | 0 automatic |
| `independent_review_unavailable` | No separate review context | Stop integration and report blocker | 0 |
| `merge_conflict` | Git conflict markers | Rebase Issue branch onto current integration tip, retest, re-review | 2 |
| `ci_failure` | Remote PR/MR check failed | Fix on a fresh context, re-review if code changed, push | 2 |
| `auth_failure` | 401 / 403 / unauthenticated | Stop immediately and ask user to re-auth | 0 |
| `rate_limit` | API rate limit | Wait 60s and retry | 3 |
| `network_error` | Timeout / connection error | Wait 30s and retry | 3 |
| `issue_unclear` | Missing acceptance criteria or ambiguous scope | Mark `failed`, preserve details, continue unrelated Issues | 0 |
| `unknown` | Unmatched error | Log exact error, mark `failed`, continue unrelated Issues | 0 |

Never retry auth indefinitely. Never force-push to the default or integration branch. Never reset a dirty worktree.

## Shared v2 validation

Use `nodes` for graph and `issues` for loop. Set `tracker.type` to `local` for namespaced IDs. Record `default_branch`, `integration.branch`, `base_sha`, `head_sha`, `reviewed_sha`, `review_verdict: CLEAN`, `independent: true` and `checks` (passed only after full verification). Use full commit IDs. Upgrade incomplete checkpoints from Git and fresh review before scheduling. Only pending or blocked plans can be previewed before initialization.

Keep an absolute worker `worktree`, `branch`, `base_sha` and `head_sha`. Record phase `prepare`, `implement`, `review`, `integrate` or `verify`. Use a separate worker worktree so integration remains checked out. Before merging persist the approved worker SHA or graph worker result. If the worker tip already reached integration, resume verification without another merge. Preserve unexpected tips and dirty trees. Clear stale approval whenever HEAD changes. For graph approval record the worker head in `reviewed_sha` with `review_verdict: CLEAN` only after integrated review covers it. Record the reviewed integration tip separately.

Completed nodes need `hard_deps`, `head_sha` and `integrated_sha`. For `shipped`, verify `delivery_sha` against the updated local default branch. Squash delivery also needs `squash_source_sha` with the delivered tree. Stop for reconciliation if concurrent target changes prevent this proof. Never mark an open Issue closed solely because its code merged.
