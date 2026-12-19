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

1. Read `docs/agents/workflow.md` frontmatter for tracker, default branch, issues directory, and domain docs. If absent, inspect `git remote -v` and suggest `/goal-workflow-setup` first.
2. Locate the PRD/SPEC (`tasks/prd-*.md`, `tasks/spec-*.md`, issue link, or current conversation). Read `GLOSSARY.md` and `docs/adr/` if present.

## Step 2: Find Prefactoring & Slice Vertically

1. **Prefactoring first:** surface real groundwork ("make the change easy, then make the easy change") as leading blocker Issues; don't invent busywork.
2. **Separate hard blockers from scheduling hints:** use a **hard dependency** only when a prerequisite's code or contract must exist first. Use a `Soft order` hint only to reduce likely same-file or shared-environment conflicts. Soft hints never block correctness.
3. **Slice by behaviour:** split large stories into narrower vertical behaviours with explicit hard dependencies; merge tiny 1–2 line criteria into related Issues.
4. **Wide-refactor exception:** for mechanical cross-codebase changes (renaming a column, retyping a symbol), sequence as **expand → migrate (batched by blast radius) → contract** so CI stays green per batch.
5. **Falsifiable criteria:** every acceptance criterion must name an observation that **fails at the base commit** and cites the PRD/SPEC requirement ID it covers. Keep brittle file paths/line numbers out of bodies.

Resolve dependency cycles before publishing. Never break a hard cycle by choosing a lower ID. If a referenced issue is missing, verify whether it was closed or moved; if not, leave it as a blocker and surface the problem.

```markdown
## Description
<End-to-end behaviour delivered and why>

## Demo path
<Single observable check proving it works>

## Acceptance Criteria
- [ ] AC-01: <Falsifiable criterion that fails at base commit> (FR-001)

## Dependencies
Blocked by: #X, #Y
Soft order: #Z
```

Omit empty dependency lines or write `None`. GitHub native blocker fields are authoritative when available; mirror hard blockers in `Blocked by:` for portability.

## Step 3: Quiz the User (Mandatory)

Present the dependency-ordered list with `Title`, `Blocked by`, and `Demo path`, then ask the user to challenge **granularity**, **demo paths** (catch any accidental horizontal slice), and **blocking edges**. Wait for confirmation before creating anything.

## Step 4: Publish Blockers-First

Create issues in topological order (blockers first so real IDs exist). First fetch existing issues and match by title, feature, and requirement IDs; update/skip matches instead of creating duplicates.

- **GitHub (`gh`):** pass `--blocked-by` (and `--parent <spec-id>` if sub-issues of a spec issue); keep `Blocked by: #X` in the body as a portable mirror.
- **GitLab (`glab`):** `glab issue create` (using `GITLAB_HOST` / `--hostname` if self-hosted) with `Blocked by: #X` in `--description`.
- **Local:** write `.goal-workflow/issues/<feature-slug>/NN-<slug>.md` with YAML frontmatter (`id: <feature>/NN`, `status: open`, `depends_on`, `soft_order`, `requirement_ids`). Follow [tracker-local.md](../goal-workflow-setup/references/tracker-local.md).

Print the created/updated Issue table, identify the unblocked **frontier** (all hard blockers `integrated` or `shipped`), and route next steps:
- Single ticket → `/implement-it <id-or-path>`
- Sequential batch → `/loop-it`
- Parallel independent frontier → `/graph`
