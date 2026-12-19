# Goal Workflow Contract (GitLab)

```yaml
---
version: 1
repository:
  default_branch: main
tracker:
  type: gitlab
  host: gitlab.com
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

- GitLab has no portable native blocker field, so `Blocked by: #N, #M` in each Issue body is authoritative.
- `delivery.auto_merge` and `delivery.auto_close` default to `false`; use these opt-ins only for bare `/ship-it`. Explicit actions replace both defaults. Commenting and deletion require separate permission.
- Record generated verification skills in `verification.skills` and add a short `## Verification Skills` section under the contract.

## Tracker Operations (`glab`)

For self-hosted instances, export `GITLAB_HOST=<host>` or pass `--hostname <host>`.

- **Auth check:** `glab auth status`
- **List open issues:** `glab issue list --state opened --per-page 100 --output json`
- **View issue:** `glab issue view <N> --comments`
- **Create issue:** `glab issue create --title "<title>" --description "<body>"` *(record `Blocked by: #X` in body)*
- **Create & inspect MR:**
  `glab mr list --source-branch <branch> --state opened`
  `glab mr create --title "<title>" --description "<body>" --source-branch <branch> --target-branch <default-branch>`
  `glab mr view --output json`
- **Merge MR:** `glab mr merge --squash --yes`
- **Comment & close issue:** `glab issue note <N> --message "<body>"` / `glab issue close <N>`
