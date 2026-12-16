---
name: goal-workflow-setup
description: "Configure this repository once for goal-workflow: detect default branch, issue tracker (GitHub, GitLab, or local markdown), verification commands, and domain doc paths, then write docs/agents/workflow.md and a pointer in CLAUDE.md or AGENTS.md. Triggers on: goal-workflow-setup, setup goal-workflow, 初始化工作流, 配置工作流."
user-invocable: true
---

# goal-workflow-setup

Create the single project-level workflow contract (`docs/agents/workflow.md`) so every downstream skill (`/prd`, `/spec`, `/to-issues`, `/implement-it`, `/loop-it`, `/graph`, `/review-it`, `/ship-it`, `/debug-it`) runs without re-asking setup questions or guessing commands.

## Step 1: Explore the Repo

Read what exists first; never ask the user facts you can observe:
- `git remote -v` and `git symbolic-ref refs/remotes/origin/HEAD` (fallback `main` / `master`)
- `CLAUDE.md` and `AGENTS.md` at repo root (check for an existing `## Goal Workflow` block)
- Build/test/lint/typecheck definitions (`package.json`, `go.mod`, `Makefile`, `pyproject.toml`, `Cargo.toml`, `.github/workflows/`)
- Domain docs: `GLOSSARY.md` and `docs/adr/`
- Existing `docs/agents/workflow.md` or `.goal-workflow/issues/`

## Step 2: Confirm Only Unsettled Choices

Summarize what you detected, then settle unresolved items one section at a time (recommended default first):

1. **Issue tracker** (recommended from `origin` remote):
   - **GitHub** (`gh` CLI)
   - **GitLab** (`glab` CLI, including self-hosted host)
   - **Local markdown** (`.goal-workflow/issues/<feature-slug>/NN-<slug>.md`, good for solo/offline repos)
   - **Other** (Jira, Linear, etc. — record workflow in one short paragraph)
2. **Verification commands**: confirm or adjust the detected `build`, `typecheck`, `lint`, and `test` commands.
3. **Domain docs**: default to single-context `GLOSSARY.md` + `docs/adr/` at repo root (only offer multi-context layout if monorepo signals exist).

## Step 3: Preview and Write

Show the user the draft `docs/agents/workflow.md` and `## Goal Workflow` block, then write on confirmation:

1. **Write `docs/agents/workflow.md`** from the matching reference template (`SKILL_DIR` = folder containing this `SKILL.md`):
   - [references/tracker-github.md](./references/tracker-github.md)
   - [references/tracker-gitlab.md](./references/tracker-gitlab.md)
   - [references/tracker-local.md](./references/tracker-local.md)
   Populate the **Repository Contract** header (default branch, tracker, host if self-hosted GitLab, build/typecheck/lint/test commands, domain doc paths).

2. **Update `CLAUDE.md` or `AGENTS.md`**:
   - If `CLAUDE.md` exists, edit it. Else if `AGENTS.md` exists, edit it.
   - If neither exists, ask the user which one to create; never create both.
   - Insert or update in-place without disturbing surrounding sections:

```markdown
## Goal Workflow

- **Contract:** `docs/agents/workflow.md` (tracker, default branch, build/test/lint commands)
- **Domain:** `GLOSSARY.md` and `docs/adr/` (read before designing or reviewing)
```

Tell the user setup is complete and they can edit `docs/agents/workflow.md` directly anytime.
