---
name: to-issues
description: "Decompose a PRD and/or SPEC into vertically-sliced, independently demoable Issues with real blocking edges, then publish to GitHub, GitLab, or Local markdown. Triggers on: /to-issues, create issues, to-issues, to-tickets, 创建issue, 拆解issue, 生成卡片."
user-invocable: true
---

# to-issues — Vertical Tracer-Bullet Issue Slicer

Turn a PRD/SPEC into small, **independently demoable** Issues, each sized for a single fresh context window and ready for `/implement-it`, `/loop-it`, or `/graph`.

## Core Rule: Tracer Bullets, Not Layers

Models naturally slice horizontally (one issue for DB, one for API, one for UI) — **reject that**.
- A **vertical slice** delivers one thin, complete behaviour across every layer it touches, verifiable alone the moment it lands.
- **Demo test:** every Issue must answer *"What can I demo when this lands?"* with a user/caller behaviour, never a layer.
- **Sizing floor:** if the whole change fits in one focused session, skip Issues and point straight to `/implement-it`.

## Step 1: Load Contract & Inputs

1. Read `docs/agents/workflow.md` for the repo's tracker (`github` / `gitlab` / `local`), default branch, and domain doc paths. If absent, inspect `git remote -v` and suggest running `/goal-workflow-setup` first.
2. Locate the PRD/SPEC (`tasks/prd-*.md`, `tasks/spec-*.md`, issue link, or current conversation). Read `GLOSSARY.md` and `docs/adr/` if present.

## Step 2: Find Prefactoring & Slice Vertically

1. **Prefactoring first:** surface real groundwork ("make the change easy, then make the easy change") as leading blocker Issues; don't invent busywork.
2. **Slice by behaviour:** split large stories into narrower vertical behaviours with explicit `Blocked by` edges; merge tiny 1–2 line criteria into related Issues.
3. **Wide-refactor exception:** for mechanical cross-codebase changes (renaming a column, retyping a symbol), sequence as **expand → migrate (batched by blast radius) → contract** so CI stays green per batch.
4. **Falsifiable criteria:** every acceptance criterion must name an observation that **fails at the base commit** and is owned solely by this Issue. Keep brittle file paths/line numbers out of bodies (inline prototype type/state snippets only if prose loses precision).

```markdown
## Description
<End-to-end behaviour delivered and why>

## Demo path
<Single observable check proving it works>

## Acceptance Criteria
- [ ] <Falsifiable criterion that fails at base commit>

## Blocked by
None | #X, #Y
```

## Step 3: Quiz the User (Mandatory)

Present the dependency-ordered list with `Title`, `Blocked by`, and `Demo path`, then ask the user to challenge **granularity**, **demo paths** (catch any accidental horizontal slice), and **blocking edges**. Wait for confirmation before creating anything.

## Step 4: Publish Blockers-First

Create issues in topological order (blockers first so real IDs exist):
- **GitHub (`gh`):** pass `--blocked-by` (and `--parent <spec-id>` if sub-issues of a spec issue); fall back to `Blocked by: #X` in the body if `gh` < v2.94 rejects the flags.
- **GitLab (`glab`):** `glab issue create` (using `GITLAB_HOST` / `--hostname` if self-hosted) with `Blocked by: #X` in `--description`.
- **Local:** write `.goal-workflow/issues/<feature-slug>/NN-<slug>.md` (per-feature folder prevents parallel races).

Print the created Issue table, identify the unblocked **frontier**, and route next steps:
- Single ticket → `/implement-it <id-or-path>`
- Sequential batch → `/loop-it`
- Parallel independent frontier → `/graph`
