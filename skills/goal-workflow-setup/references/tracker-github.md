# Goal Workflow Contract (GitHub)

## Repository Contract

- **Tracker:** `github` (`gh` CLI)
- **Default branch:** `<main|master>`
- **Build:** `<command or none>`
- **Typecheck:** `<command or none>`
- **Lint:** `<command or none>`
- **Test:** `<command>`
- **Domain docs:** `GLOSSARY.md`, `docs/adr/` (if present)

## Tracker Operations (`gh`)

- **Auth check:** `gh auth status`
- **List open issues:** `gh issue list --state open --json number,title,labels,body --limit 100`
- **View issue + comments:** `gh issue view <N> --comments`
- **Create issue (with native blocker/parent):**
  ```bash
  gh issue create --title "<title>" --body "<body>" --blocked-by <comma-ids> --parent <spec-id>
  ```
  *(If `gh` < v2.94 rejects `--blocked-by`/`--parent`, omit them and write `Blocked by: #X` in the body.)*
- **Create & inspect PR:**
  `gh pr create --title "<title>" --body "<body>"` / `gh pr view --json baseRefName --jq .baseRefName` / `gh pr checks`
- **Merge PR:** `gh pr merge --squash --delete-branch`
- **Comment & close issue:** `gh issue comment <N> --body "<body>"` / `gh issue close <N> --reason completed`
