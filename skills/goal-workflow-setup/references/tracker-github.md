# Goal Workflow Contract (GitHub)

```yaml
---
version: 1
repository:
  default_branch: main
tracker:
  type: github
  host: github.com
  issues_dir: null
checks:
  build: "none"
  typecheck: "none"
  lint: "none"
  test: "<command>"
domain:
  glossary: GLOSSARY.md
  adr: docs/adr/
execution:
  concurrency: 3
  max_retries: 2
review:
  independent: true
  max_rounds: 2
delivery:
  auto_merge: false
  auto_close: false
verification:
  skills: []
---
```

## Contract Rules

- GitHub native blocker fields are authoritative; mirror them as `Blocked by: #N, #M` in the Issue body for portability.
- `delivery.auto_merge` and `delivery.auto_close` default to `false`; use these opt-ins only for bare `/ship-it`. Explicit actions replace both defaults. Commenting and deletion require separate permission.
- Record generated verification skills in `verification.skills` and add a short `## Verification Skills` section under the contract.

## Tracker Operations (`gh`)

- **Auth check:** `gh auth status`
- **List open issues:** `gh issue list --state open --json number,title,labels,body,blockedBy --limit 100`
- **View issue + comments:** `gh issue view <N> --comments`
- **Create issue (with native blocker/parent):**
  ```bash
  gh issue create --title "<title>" --body "<body>" --blocked-by <comma-ids> --parent <spec-id>
  ```
  *(If `gh` < v2.94 rejects `--blocked-by`/`--parent`, omit them and write `Blocked by: #X` in the body.)*
- **Create & inspect PR:**
  `gh pr list --head <branch> --state open` / `gh pr create --title "<title>" --body "<body>"` / `gh pr view --json baseRefName --jq .baseRefName` / `gh pr checks`
- **Merge PR:** `gh pr merge --squash`
- **Comment & close issue:** `gh issue comment <N> --body "<body>"` / `gh issue close <N> --reason completed`
