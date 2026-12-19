# Forge Commands (`gh` / `glab`)

Run only the commands for authorized stages. Stop after PR/MR creation for `--pr`.

## GitHub (`gh`)

```bash
# Commit & push
git checkout -b feat/issue-42-short-desc   # if still on default branch
git add <scoped-files>
git commit -m "Add feature X (#42)"
git push -u origin feat/issue-42-short-desc

# Check for an existing PR before creating one
gh pr list --head feat/issue-42-short-desc --state open --json number,url

# Create PR (skip if an open PR already exists)
gh pr create --title "Add feature X" --body "$(cat <<'EOF'
## Summary
- <key change>

Refs #42

## Evidence
- **Before:** <failing check or behavior>
- **After:** <passing command + count>

## Merge Danger
- **Door:** Two-way (additive, no schema change)
- **Blast Radius:** Isolated (`<module>`)

## Test plan
- [x] <test/lint command>
EOF
)"

# Verify checks, merge, comment, cleanup
gh pr checks
gh pr merge --squash --delete-branch
gh issue comment 42 --body "## 实现总结\n..."
gh issue close 42 --reason completed   # only if still open
git checkout main && git pull
```

## GitLab (`glab`, including self-hosted)

Set `GITLAB_HOST=<host>` or pass `--hostname <host>` for self-hosted instances.

```bash
glab auth status --hostname <host>
glab mr list --source-branch feat/issue-42-short-desc --state opened

glab mr create \
  --title "Add feature X" \
  --description "$(cat <<'EOF'
## Summary
- <key change>

Refs #42
EOF
)" \
  --source-branch feat/issue-42-short-desc \
  --target-branch main

glab mr view <mr-number> --web
glab mr view <mr-number> --output json
glab mr merge <mr-number> --squash --remove-source-branch --yes
glab issue note 42 --message "## 实现总结\n..."
glab issue close 42   # only if still open
git checkout main && git pull
```
