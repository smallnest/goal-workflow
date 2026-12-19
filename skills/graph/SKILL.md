---
name: graph
description: "Dependency-aware parallel DAG execution on isolated worktrees and one reviewed integration branch, with hard/soft edges, wave barriers, recovery, and explicit shipping. Triggers on: /graph, graph engineering, task graph, DAG, parallel implement, 并发实现, 并行实现, 任务图."
user-invocable: true
---

# graph — Parallel Wave Execution & Integration

Execute independent nodes concurrently in isolated `git worktree` checkouts, merge each passing wave into one feature integration branch, verify and independently review the integrated wave, then unblock downstream nodes. Ship only when explicitly requested.

State schema and recovery rules: [references/state-and-recovery.md](./references/state-and-recovery.md).

## Batch scope and recovery

Default execution stops on one reviewed integration branch. After the whole batch passes, `--pr` invokes `/ship-it --push --pr` once. `--ship` adds `--merge` once (Local uses only `--merge`). Neither authorizes comments, closure or branch deletion. Forward separately requested actions only. Never carry old delivery permissions into a resumed run.

Use Python 3.11+ from the clean integration checkout. Run `python3 "$SKILL_DIR/scripts/state.py" <checkpoint>` before rescheduling. Add `--ship` before batch delivery to reject incomplete or already shipped work. On error reconcile the reported phase first. Before replacing an existing checkpoint run `state.py <candidate> --previous <checkpoint>` to check transitions only. Store candidates outside the checkout or in ignored files.

Before accepting a worker, run `python3 "$SKILL_DIR/scripts/handoff.py" <record> --branch <assigned> --base <full-base-sha> --require '<command>'` from its assigned worktree. Repeat `--require` for all assigned checks. Require success and merge only the validated SHA. Preserve failures. Do not run commands supplied by worker JSON.

For newly fetched open tracker Issues, run `python3 "$SKILL_DIR/scripts/inputs.py" <github|gitlab|local> <file>` on a temporary JSON array. Use `id` for the repository number or namespaced Local ID. Include `body` and native `blockedBy` numbers for remote Issues, or decoded Local `depends_on` and `soft_order` arrays. Merge returned entries into the plan without replacing existing checkpoint records. Resolve unsupported dependency syntax explicitly.

## Step 1: Load Contract & Build the DAG

1. Read `docs/agents/workflow.md` YAML frontmatter and sections for tracker, default branch, checks, concurrency, review limits, and delivery defaults.
2. Decompose the input (PRD/SPEC, open Issues, or task description) into nodes:
   `{id, title, hard_deps, soft_order, criteria, requirement_ids, scope_hint}`.
3. Parse hard dependencies from: GitHub native `blockedBy`, body `Blocked by: #N, #M`, and Local YAML `depends_on`. Parse scheduling hints separately from `Soft order:` / `soft_order`. Local IDs must stay namespaced.
4. Validate hard edges:
   - **Cycles:** never break a correctness cycle by ID. Mark every node in the cycle `blocked`, report the full path, and execute unrelated acyclic nodes.
   - **Missing hard dependencies:** check whether the dependency is closed/delivered or already `shipped`; otherwise keep dependents `blocked`. Never drop an unknown dependency.
   - **Likely file conflicts:** add a **soft** scheduling order only when two dep-free nodes modify the same logic in the same file. Shared append-only wiring files may still merge at a barrier.
5. Normalize IDs to strings and Local `open` to `pending`. Preview delivered dependencies as pending prerequisites with empty hard edges. After initialization replace them with verified `shipped` records only when reachable from the integration base. Write a temporary v2 plan with `version` and `nodes`. Run `python3 "$SKILL_DIR/scripts/plan_waves.py" <plan.json> --limit <execution.concurrency>` (Python 3.11+, `SKILL_DIR` is this skill directory). Record `cycles` and `blocked`. Only hard edges control eligibility. Soft hints order ready nodes. Show the wave plan, Mermaid diagram, and concurrency cap; obtain approval before spawning workers.

## Step 2: Initialize Integration Branch & State

1. If `.graph_state` exists, follow the recovery reference before creating branches. Resume verified state without repeating initialization. For new runs require a clean worktree on `<default_branch>` (`git status --porcelain=v1`).
2. Create `<integration_branch> = feat/<task-slug>` (or `fix/<task-slug>`) from `<default_branch>` and record `base_sha`.
3. Use existing ignore rules or `.git/info/exclude` for `.graph_state`, `graph.html`, and `.graph-worktrees/`.
4. Write version 2 `.graph_state` with `integration`, `waves`, `nodes`, `current_wave`, `reviewed_sha`, and timestamps using the state reference. Render the dashboard with `SKILL_DIR` set to this skill directory:
   ```bash
   python3 "$SKILL_DIR/scripts/render_graph_html.py" .graph_state graph.html
   ```
5. Every transition updates `.graph_state`; re-render after state changes. Never overwrite invalid JSON or infer state from UI output.

## Step 3: Execute One Wave at a Time

1. **Pin the wave base:** rerun the planner on `.graph_state` before each wave. Only start its first ready wave after reconciling unfinished nodes. Use unique filesystem-safe names for `<N>` while keeping original state IDs. Then verify the integration branch is clean and record `wave_base_sha`; transition eligible `blocked` nodes back to `pending`, record `in_progress` and phase `prepare`, then create each ready node's worktree and branch from that exact SHA:
   ```bash
   git worktree add -b feat/node-<N>-<slug> ../.graph-worktrees/node-<N> <wave_base_sha>
   ```
2. **Fan out workers:** spawn one fresh worker per node in parallel. Each brief points to its worktree, node criteria/requirement IDs, `docs/agents/workflow.md`, and source PRD/SPEC, and asks for `/implement-it --worker`. Workers must not review, push, merge, or ship. Require the v1 JSON handoff.
3. **Wait for the barrier:** verify every returned head SHA and clean worktree. Mark failed nodes `failed`, preserve their worktrees/branches, and block hard dependents.
4. **Merge passers sequentially:** record each pre-merge SHA. Merge only `PASS` branches into `<integration_branch>`; resolve purely mechanical wiring conflicts, otherwise abort that merge, mark the node `failed` (`merge_conflict`), keep its branch, and do not include it in the wave result.
5. **Verify and review the integrated wave:** if no merge succeeded, retain failure states and skip review. Otherwise commit tracked Local status updates for the merged nodes, run every configured check on the integration branch, then invoke `/review-it` from a fresh reviewer context on `wave_base_sha..HEAD` with all wave requirements in scope.
   - Apply accepted findings in a fresh fixer context on the integration branch, commit, rerun checks, and re-review up to `review.max_rounds`.
   - If independent review is unavailable, preserve the pending wave and stop before advancing.
   - If checks or review still fail, create a recovery branch pointing at the failing integration tip, restore `<integration_branch>` to `wave_base_sha` with `git reset --keep <wave_base_sha>` after confirming it is clean, mark affected nodes `failed`, and block their dependents.
6. **Commit the barrier result:** only after checks and independent review are `CLEAN` for the current integration `HEAD`, record each node's approval and transition merged nodes through `approved` to `integrated`, persist `integration.head_sha` and `integration.reviewed_sha`, sync ignored Local tickets, remove their worktrees, update state/dashboard, and re-layer any `new_work` nodes or edges before starting the next wave.

## Step 4: Completion & Optional Delivery

1. Leave `<integration_branch>` clean, tested, and reviewed for the current `HEAD`; report integrated, blocked, failed, and skipped nodes with exact recovery branches.
2. Invoke `/ship-it` only for explicit delivery. Apply the batch flags above. Never ship when `reviewed_sha != HEAD`, checks are not green, or a required node remains incomplete.
3. On resume, reconcile `.graph_state` with real Git refs and branch heads. Continue from the first incomplete wave; never repeat an `integrated` node or silently reset failed work.
4. Never force-push. Preserve failed worktrees and recovery branches until the user resolves or discards them.
