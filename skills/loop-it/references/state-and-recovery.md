# `.loop-state.json` Schema & Error Recovery

## State File Format

Keep `.loop-state.json` in `.gitignore` at repo root. Update after every status transition; never silently overwrite invalid JSON.

```json
{
  "version": 1,
  "started_at": "2026-06-09T10:00:00Z",
  "updated_at": "2026-06-09T10:30:00Z",
  "platform": "github",
  "host": "github.com",
  "repo": "owner/repo",
  "issues": {
    "3": {
      "status": "done",
      "branch": "feat/issue-3-add-priority",
      "commits": ["abc1234"],
      "attempts": 1,
      "completed_at": "2026-06-09T10:15:00Z"
    },
    "4": {
      "status": "failed",
      "phase": "implement",
      "error_class": "test_failure",
      "branch": "feat/issue-4-filter-tasks",
      "attempts": 3,
      "last_error": "TestFilterPriority failed: expected 3, got 0"
    }
  }
}
```

Valid statuses: `pending | in_progress | done | shipped | skipped | failed | blocked`.

## Error Classification & Recovery

| `error_class` | Signal | Recovery strategy | Max retries |
|---|---|---|---|
| `build_failure` | Compile / type error | Read compiler output, fix code, rebuild | 3 |
| `test_failure` | Failing assertion / suite | Inspect failure output, fix implementation, rerun | 3 |
| `lint_failure` | Formatter / linter error | Run auto-fix / repair rule violation, rerun | 2 |
| `merge_conflict` | Git conflict markers | Rebase onto `<default_branch>`, resolve, retest | 2 |
| `ci_failure` | Remote PR/MR check failed | Inspect CI log, fix locally, push | 2 |
| `auth_failure` | 401 / 403 / CLI unauthenticated | Stop immediately and ask user to re-auth | 0 |
| `rate_limit` | API rate limit | Wait 60s and retry | 3 |
| `network_error` | Timeout / connection error | Wait 30s and retry | 3 |
| `issue_unclear` | Missing ACs, unactionable | Mark `failed` (`issue_unclear`), move on | 0 |
| `unknown` | Unmatched error | Log full error, mark `failed`, move on | 0 |

Never retry indefinitely and never force-push to `<default_branch>`.
