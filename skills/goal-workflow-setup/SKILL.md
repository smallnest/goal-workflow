---
name: goal-workflow-setup
description: "Configure this repository once for goal-workflow: detect default branch, issue tracker (GitHub, GitLab, or local markdown), verification commands, and domain doc paths, then write docs/agents/workflow.md and a pointer in CLAUDE.md or AGENTS.md. Triggers on: goal-workflow-setup, setup goal-workflow, 初始化工作流, 配置工作流."
user-invocable: true
---

# goal-workflow-setup

Create or update the single project-level workflow contract (`docs/agents/workflow.md`) so every downstream skill reads the same tracker, checks, execution limits, review policy, and delivery defaults.

## Step 1: Explore the Repo

Read what exists first; never ask the user facts you can observe:
- Existing `docs/agents/workflow.md`: record its `version`, configured values, and custom sections.
- `git remote -v` and `git symbolic-ref refs/remotes/origin/HEAD` (fallback `main` / `master`).
- `CLAUDE.md` and `AGENTS.md` at repo root (check for an existing `## Goal Workflow` block).
- Build/test/lint/typecheck definitions (`package.json`, `go.mod`, `Makefile`, `pyproject.toml`, `Cargo.toml`, `.github/workflows/`).
- Domain docs (`GLOSSARY.md`, `docs/adr/`) and existing `.goal-workflow/issues/`.
- Available tracker and verifier capabilities (`gh auth status`, `glab auth status`, local issue dir, existing `verify-*` skills).

If the contract has `version > 1`, stop and report that this skill cannot safely downgrade or rewrite it. If it has version 1, preserve compatible custom fields and sections and show only proposed changes.

## Step 2: Confirm Only Unsettled Choices

Summarize what you detected, then settle unresolved items one section at a time (recommended default first):

1. **Issue tracker** (recommended from `origin` remote):
   - **GitHub** (`gh` CLI)
   - **GitLab** (`glab` CLI, including self-hosted host)
   - **Local markdown** (`.goal-workflow/issues/<feature-slug>/NN-<slug>.md`, good for solo/offline repos)
   - **Other** (Jira, Linear, etc. — record workflow in one short paragraph)
2. **Verification commands**: confirm or adjust the detected `build`, `typecheck`, `lint`, and `test` commands.
3. **Domain docs**: default to single-context `GLOSSARY.md` + `docs/adr/` at repo root (only offer multi-context layout if monorepo signals exist).
4. **Execution & delivery defaults**: confirm `execution.concurrency` (default 3), `execution.max_retries` (default 2), `review.max_rounds` (default 2), and keep `delivery.auto_merge` / `delivery.auto_close` false unless the user explicitly opts in.

## Step 3: Preview and Write

Validate the decoded candidate frontmatter as temporary JSON using `python3 "$SKILL_DIR/scripts/inputs.py" contract <file>`. Resolve errors before writing. Keep only the Markdown contract in the repository.

Show the user the draft `docs/agents/workflow.md` and `## Goal Workflow` block, then write on confirmation:

1. **Write `docs/agents/workflow.md`** from the matching reference template (`SKILL_DIR` = folder containing this `SKILL.md`):
   - [references/tracker-github.md](./references/tracker-github.md)
   - [references/tracker-gitlab.md](./references/tracker-gitlab.md)
   - [references/tracker-local.md](./references/tracker-local.md)
   Keep the machine-readable YAML frontmatter as the single source for repository defaults. Populate `version: 1`, tracker details, commands, domain docs, execution/review/delivery policy, and verification skills. Keep explanatory Markdown below the frontmatter concise.

2. **Update `CLAUDE.md` or `AGENTS.md`**:
   - If `CLAUDE.md` exists, edit it. Else if `AGENTS.md` exists, edit it.
   - If neither exists, ask the user which one to create; never create both.
   - Insert or update in-place without disturbing surrounding sections:

```markdown
## Goal Workflow

- **Contract:** `docs/agents/workflow.md` (tracker, default branch, build/test/lint commands)
- **Domain:** `GLOSSARY.md` and `docs/adr/` (read before designing or reviewing)
```

Report the contract version, tracker, default branch, verification command summary, and any preserved custom sections. Tell the user `docs/agents/workflow.md` is the single source and can be updated directly or by re-running setup incrementally.
