---
name: verify-it
description: "Generate and maintain a project-local verification skill (verify-<app>) with a user-POV feature map to launch, health-check, drive, capture proof, and clean up real apps (Web, CLI/TUI, API, desktop). Triggers on: /verify-it, create verification skill, maintain verification skill, audit verify skill, 生成验证技能, 维护验证技能, 端到端验证脚手架."
user-invocable: true
---

# Verify It — Project Verification Skill Generator & Upkeep Loop

Every serious project needs a repeatable, scripted way for an agent to drive the real app like a user and prove behavior end to end. `verify-it` has two modes:
- **Mode A (Generate):** When the repo has no `verify-*` skill yet, interview the codebase and generate a tested, project-local `verify-<app>` skill plus a `features/` map.
- **Mode B (Maintain):** When a `verify-*` skill already exists (or the user asks to audit/update it), verify every feature file against source and drive every feature live to eliminate drift.

Outputs from `verify-<app>` feed directly into `/implement-it`, `/review-it`, `/walkthrough`, and `/ship-it` as verifiable evidence. Record every run in `tasks/verification/<slug>.json` using [references/evidence-format.md](./references/evidence-format.md) so later skills can consume exact commands, outcomes, commit identity, and artifact paths.

---

## Verification records

Before citing a passing record, run `python3 "$SKILL_DIR/scripts/evidence.py" <record.json> --require <id>` from the tested repository root (`SKILL_DIR` is this skill directory). Repeat `--require` for each expected check from the contract and acceptance criteria. Reject nonzero exits. Report failed or missing observations as unverified and rerun checks when possible. A valid record cannot replace independent review.

## Target Skill Directory (Cross-Agent)

Detect where the repository stores project-local skills:
1. Check existing directories in priority order: `.claude/skills/`, `.agents/skills/`, `.cursor/skills/`.
2. If one already contains project skills, put `verify-<app>/` there.
3. If none exist yet, default to `.claude/skills/verify-<app>/` (and keep helper paths relative to the skill directory so any agent can run them).

---

## Mode A: Generate (`verify-<app>`)

Write the generated skill for a future agent reading it cold mid-task, not for a human.

### Step 1: Interview the Repo, Not the User

Answer these from `docs/agents/workflow.md` and the codebase first; ask the user *only* for facts you cannot observe (e.g., staging URL or the environment variable name holding auth — never ask for raw secret values):
- **Surface:** Web UI, CLI/TUI, HTTP/gRPC API, desktop app, mobile app, or library? Pick the primary user surface and note secondary ones.
- **Run:** Exact local build/start command (prefer `package.json`, `Makefile`, `go.mod`, `pyproject.toml`, `README` quickstart), ports, env vars, migrations, and seed data.
- **Drive:** Existing test harnesses first (Playwright, Cypress, expect/PTY scripts, curl collections, debug endpoints); otherwise choose the cleanest generic recipe (browser/CDP for Web/Electron, isolated PTY/tmux for CLI/TUI, HTTP client for services).
- **Observe:** Concrete proof artifacts — screenshots, ARIA/DOM snapshots, terminal transcripts, HTTP status/bodies, logs, exit codes, and persisted DB/file state.
- **Isolate:** Can two instances run concurrently with isolated ports, temp data dirs, and browser profiles? If not, state that clearly and refuse to double-drive a shared instance.

**Broken-base rule:** If the checkout does not build or start as-is, fix or report the exact blocker first — never build a verification skill on a broken baseline.

### Step 2: Write `verify-<app>/SKILL.md`

Include YAML frontmatter (`name: verify-<app>`, `description` naming the app, surface, and trigger scenarios) and six concrete sections with **zero placeholders**:

1. **Launch:** Exact command starting from an empty/disposable data dir (including migrations and seed data), plus how to know it is *usable* (not merely listening on a port — init scripts may still be running). For short-lived CLIs/TUIs, launch means build/install once and run each drive in its own isolated PTY/tmux session.
2. **Doctor:** One read-only command/check answering *"is this instance healthy and ours to drive?"* — process alive, expected build/commit revision, port owned by this run, auth valid.
3. **Drive:** Literal harness recipes using real selectors/commands from this repo. Prefer stable handles (ARIA roles/labels, `data-testid`, CLI flags, exact routes) over brittle coordinates or tab order.
4. **Evidence:** Where proof artifacts are saved and the proof contract:
   - Exercise the real user path (no internal setters or test-only backdoors).
   - Capture both the action and the resulting persisted state (read-only second view or DB/file check).
   - Mock only where production already isolates an external boundary.
   - Verify what any `--dry-run` / test mode actually skips by observing network/files/git refs rather than trusting flag names.
5. **Cleanup:** Kill *only* PIDs/containers started by this verification run (never `pkill` by generic name). Remove temporary scratch state while **preserving proof artifacts** at their named path.
6. **Helpers:** Any helper script shipped inside the skill directory must be executable (`chmod +x`) with exact CLI usage documented in `SKILL.md`.

### Step 3: Seed the Feature Map

Create `<skill-dir>/features/README.md` and top **3–5 user-facing feature files** modeled after [references/feature-map-example/](references/feature-map-example/):
- `features/README.md`: baseline preconditions, driving conventions, proof/skip rules, and index of feature files.
- Each feature file uses one intro paragraph and **exactly four H2 sections**:
  1. `## Sub-features`
  2. `## How to get to it (user POV)`
  3. `## Driving it with <harness>` (starts with `Preconditions:`, then bold-labeled action + exact command + observable result)
  4. `## Gotchas`

**Honesty rule:** If seed data or preconditions block a journey, record the unmet prerequisite in `Gotchas` and report failure — never weaken a journey to fake a pass.

### Step 4: Self-Proof Gate (Mandatory)

A generated verification skill that was never executed is a draft, not a deliverable. Before finishing:
1. Run `Launch` → `Doctor` → `Drive` on **at least one** mapped feature → capture `Evidence` → run `Cleanup`.
2. Verify proof artifacts **still exist** at the named output path after cleanup.
3. Clean up on failed iterations too so broken attempts never strand processes or ports.
4. If verified in a stand-in environment (e.g., local container vs. remote VM), explicitly list every setup step the stand-in covered that remains unverified on the real target.
5. **Register in contract:** if `docs/agents/workflow.md` exists, add the generated `<skill-dir>/SKILL.md` path to `verification.skills: []` so downstream skills can discover it.
6. **Write evidence record:** create `tasks/verification/<slug>.json` in the documented format with the tested `head_sha`, worktree state, each check's status/exit code/observed result, and surviving artifact paths. Keep failed or blocked runs as records too.

---

## Mode B: Maintain (`audit` / `maintain`)

Use when `verify-<app>/` already exists and code has evolved.

### Edit Scope Contract

Only edit files inside the verification skill's own directory (`SKILL.md`, `features/`, owned helpers). **Never edit product code during a maintenance pass.** If app behavior disagrees with the map:
- Map is outdated -> **doc drift** (fix the map).
- Harness selector/script broke on working app -> **harness gap** (fix the harness).
- App itself is broken -> **product gap** (report it honestly; do not hide it in docs).

### Maintenance Workflow

1. **Locate & Index Hygiene:** Check `features/README.md` against sibling `.md` files; fix missing, duplicate, or dead links.
2. **Parallel Source Wave:** Spawn one read-only subagent per feature file concurrently. Each returns: feature summary, source entry points, suspected drift with `file:line` citations, and one concise live-verification recipe.
3. **Reconcile:** Merge overlapping recipes into minimal app states, spot-check cited drift, and scan recent `git log` churn for unmapped user-facing features.
4. **Live Pass (Required even if source looks clean):** Drive every feature serially under the skill's Launch model while holding three invariants:
   - Run `Doctor` before first drive, on each fresh CLI session, and after any failed drive (reset/relaunch if UI is wedged).
   - Confirm captured evidence survives every cleanup step.
   - Clean up residue from failed drives as well as passing ones.
   - Re-drive any harness fix live before finishing.
   - Mark unreachable features `verified-unreachable` only with the exact missing prerequisite and attempted command/route.
5. **Write evidence record:** write `tasks/verification/<slug>.json` with the tested commit/worktree, every feature result, exact commands, observed results, and proof artifact paths. Mark skipped/unreachable checks explicitly under `checks` or `unverified`; never omit them to inflate coverage.
6. **Report Outcome:** Declare exactly one status:
   - **`clean`** — all mapped features verified from source and live run; no edits needed.
   - **`changed`** — verified corrections applied to the skill/map/helpers (re-read changed files and confirm live proof).
   - **`blocked`** — coverage or proof could not complete; state the exact blocker.
