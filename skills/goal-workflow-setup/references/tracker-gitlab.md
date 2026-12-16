# Goal Workflow Contract (GitLab)

## Repository Contract

- **Tracker:** `gitlab` (`glab` CLI)
- **GitLab host:** `<gitlab.com or self-hosted hostname>`
- **Default branch:** `<main|master>`
- **Build:** `<command or none>`
- **Typecheck:** `<command or none>`
- **Lint:** `<command or none>`
- **Test:** `<command>`
- **Domain docs:** `GLOSSARY.md`, `docs/adr/` (if present)

## Tracker Operations (`glab`)

For self-hosted instances, export `GITLAB_HOST=<host>` or pass `--hostname <host>`.

- **Auth check:** `glab auth status`
- **List open issues:** `glab issue list --state opened --per-page 100 --output json`
- **View issue:** `glab issue view <N> --comments`
- **Create issue:** `glab issue create --title "<title>" --description "<body>"` *(record `Blocked by: #X` in body)*
- **Create & inspect MR:**
  `glab mr create --title "<title>" --description "<body>" --source-branch <branch> --target-branch <default-branch>`
  `glab mr view --output json`
- **Merge MR:** `glab mr merge --squash --remove-source-branch --yes`
- **Comment & close issue:** `glab issue note <N> --message "<body>"` / `glab issue close <N>`
