---
name: graph
description: "Parallel DAG execution engine: convert a task, PRD, SPEC, or open Issues into a dependency-layered wave graph, implement each wave's independent nodes concurrently in isolated git worktrees, merge them sequentially into ONE integration branch per wave barrier, then run one unified independent /review-it. Triggers on: /graph, graph engineering, task graph, DAG, parallel implement, 并发实现, 并行实现, 任务图."
user-invocable: true
---

# graph — Parallel Wave Execution onto an Integration Branch

Execute independent work items concurrently in isolated `git worktree` checkouts, merge passing branches into **one shared integration branch** at each wave barrier, and run unified verification + independent review once all waves land.

> **Why one integration branch?** Having N parallel subagents each run `/ship-it` directly against `main` causes merge races, out-of-date PR failures, and unreviewed half-states. Merge into `<integration-branch>` locally at the barrier; review and ship once cleanly.

## Step 1: Load Contract & Build the DAG

1. Read `docs/agents/workflow.md` (`tracker`, `default_branch`, build/test/lint commands).
2. Decompose the input (PRD/SPEC, open Issues from GitHub/GitLab/Local, or task description) into nodes:
   `{ id, title, deps, criteria, scope_hint }`.
   Parse dependency lines matching `Blocked by:`, `Depends on:`, `Dependencies:`, `requires #N`, plus native GitHub `blockedBy`.
3. Validate the DAG:
   - **Cycles:** warn and break by lowest node ID.
   - **Dangling deps:** warn and drop nonexistent IDs.
   - **Scope collisions:** if two dep-free nodes modify the **same logic in the same file**, add a soft edge (lower ID first). *(Hot-file exception: shared append-only wiring files like `router.go` / `index.ts` merge at the barrier and do not force serialization.)*
4. Layer into waves via Kahn's algorithm, print the wave plan + Mermaid diagram, confirm max concurrency (default 3–4), and wait for user approval.

## Step 2: Initialize Integration Branch & Live Tracker

1. Pre-flight: clean working tree on `<default_branch>` (`git status --porcelain`).
2. Create the integration branch: `git checkout -b feat/<task-slug> <default_branch>`.
3. Ensure `.gitignore` contains `.graph_state` and `graph.html`. Write initial `.graph_state` (`current_wave: 0`, all nodes `pending`) and render `graph.html` using `SKILL_DIR` (the directory holding this `SKILL.md`):
   ```bash
   python3 "$SKILL_DIR/scripts/render_graph_html.py" .graph_state graph.html
   ```

## Step 3: Execute Wave by Wave (Fan-Out → Barrier Merge)

For each wave:

1. **Create per-node worktrees from `<integration-branch>`:**
   ```bash
   git worktree add -b feat/node-<N>-<slug> ../.graph-worktrees/node-<N> feat/<task-slug>
   ```
2. **Fan out in parallel (single response, multiple subagent calls):**
   Each subagent brief passes pointers (worktree path, node criteria, `docs/agents/workflow.md`, PRD/SPEC path) and instructs it to:
   - Stay inside its worktree and `scope_hint`;
   - Implement via `/implement-it`'s TDD + verification loop (do **not** run `/ship-it` or push);
   - Merge any updated `<integration-branch>` tip if needed, ensure all tests pass, commit on `feat/node-<N>-<slug>`, and return `PASS/FAIL`, changed files, and `NEW_WORK: <none or new node/edge>`.
3. **Fan-in barrier (wait for ALL wave nodes):**
   - For each `PASS` node, merge `feat/node-<N>-<slug>` into `feat/<task-slug>` sequentially, resolve any wiring conflicts, mark node `merged`, and remove its worktree (`git worktree remove ...` + delete temp node branch).
   - Keep `FAIL` worktrees intact, mark node `failed`, and mark downstream dependents `blocked`.
   - Run the repo's full test/build command on `feat/<task-slug>` to verify wave integration.
   - Update `.graph_state`, re-render `graph.html`, and re-layer remaining nodes if `NEW_WORK:` surfaced new dependencies.

## Step 4: Unified Independent Review & Delivery

1. Spawn a **fresh independent subagent** (not any wave implementer) to run `/review-it` on `<default_branch>...feat/<task-slug>`.
2. Fix any accepted findings in a fresh subagent and re-verify full tests on `feat/<task-slug>`.
3. Leave the clean, green `feat/<task-slug>` branch ready for the user — or run `/ship-it` (`status: "shipped"`) only if the user explicitly requested shipping.
