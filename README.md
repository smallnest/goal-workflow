# goal-workflow

English | [简体中文](./README_CN.md)

A lean, cohesive AI software engineering workflow — from repo setup and PRD to vertical Issues, TDD implementation, independent review, and shipping.

```text
/goal-workflow-setup (once)
  ↓
/prd → /spec (optional) → /to-issues
  ↓
/implement-it (single) | /loop-it (serial) | /graph (parallel → integration branch)
  ↓
/review-it (independent two-axis + optional adversarial) → /ship-it
```

<p align="center">
  <img src="docs/workflow_en.svg" alt="Goal Workflow Pipeline" width="840">
</p>

## Quick Start

> ⚡ **5-minute Quickstart + Matt's Skills / pstack migration guide:** [docs/quickstart.html](docs/quickstart.html)

```bash
npx skills add smallnest/goal-workflow
```

1. Run `/goal-workflow-setup` once inside your repo to detect its default branch, issue tracker (`github`, `gitlab`, or `local`), and verification commands into `docs/agents/workflow.md`.
2. Pick the path that matches the task size:
   - **Single session:** `/prd` (optional) → `/implement-it` → `/ship-it`
   - **Coupled backlog:** `/prd` → `/spec` → `/to-issues` → `/loop-it`
   - **Parallel modules:** `/prd` → `/spec` → `/to-issues` → `/graph` (merges into one integration branch)
   - **Bug / perf forensics:** `/debug-it` → `/review-it` → `/retro-it`

## Skills

<!-- SKILLS:START -->
### Core Delivery Spine

| Command | Description |
|---------|-------------|
| [`/goal`](./skills/goal/SKILL.md) | Route a goal with `--plan`, `--execute`, `--resume` or read-only `--status` |
| [`/goal-workflow-setup`](./skills/goal-workflow-setup/SKILL.md) | Versioned, incrementally updatable repo contract for tracker, checks, execution and delivery |
| [`/prd`](./skills/prd/SKILL.md) | Codebase-grounded frontier grilling + domain sharpening -> PRD (`--strict` EARS/DbC) |
| [`/spec`](./skills/spec/SKILL.md) | Unslopped technical SPEC + test seams + rejected alternatives & compatibility |
| [`/to-issues`](./skills/to-issues/SKILL.md) | Vertical Issues with hard blockers, soft ordering hints, stable IDs, and deduplicated publishing |
| [`/implement-it`](./skills/implement-it/SKILL.md) | Seam-first vertical TDD in standalone mode or coordinator-driven `--worker` mode |
| [`/loop-it`](./skills/loop-it/SKILL.md) | Checkpointed serial DAG runner on one feature integration branch |
| [`/graph`](./skills/graph/SKILL.md) | Parallel wave runner with hard/soft edges, integrated wave review, rollback and resume |
| [`/review-it`](./skills/review-it/SKILL.md) | Snapshot-bound independent two-axis review with exact staged/unstaged/untracked scope |
| [`/ship-it`](./skills/ship-it/SKILL.md) | Stage-gated delivery: commit, push, PR/MR, merge, close only as explicitly authorized |

### Engineering Companions

| Command | Description |
|---------|-------------|
| [`/debug-it`](./skills/debug-it/SKILL.md) | Red-capable loop -> minimise -> falsifiable hypotheses -> root-cause fix |
| [`/verify-it`](./skills/verify-it/SKILL.md) | Generate/maintain `verify-<app>` and write machine-readable evidence records |
| [`/retro-it`](./skills/retro-it/SKILL.md) | Post-session retrospective encoding guardrails at highest leverage level |
| [`/walkthrough`](./skills/walkthrough/SKILL.md) | Phase-2 walkthrough with plain opening and acceptance evidence index |
| [`/understand`](./skills/understand/SKILL.md) | Interactive diff review webpage with scope hashes and stale-snapshot detection |
| [`/code-to-spec`](./skills/code-to-spec/SKILL.md) | Evidence-labeled reverse SPEC with incremental updates and defect separation |
| [`/smell`](./skills/smell/SKILL.md) | Context-validated architecture smells, complexity & optional `--audit` trajectory |
| [`/refactor`](./skills/refactor/SKILL.md) | Small-step refactoring with baseline behavior contract and before/after proof |
| [`/superman`](./skills/superman/SKILL.md) | Superman mode: five extreme engineering mandates |

### Optional Skill Modes

| Mode | Base Skill | When to Use & What It Adds |
|------|------------|----------------------------|
| [`/prd --strict`](./skills/prd/references/formal-spec.md) | [`/prd`](./skills/prd/SKILL.md) | Formal 5-pattern EARS + Design-by-Contract (`Preconditions` / `Postconditions` / `Invariants`) |
| [`/prd --lite`](./skills/prd/SKILL.md) | [`/prd`](./skills/prd/SKILL.md) | Goal, boundaries and observable acceptance criteria |
| [`/spec --lite`](./skills/spec/SKILL.md) | [`/spec`](./skills/spec/SKILL.md) | Goal, boundaries and observable acceptance criteria |
| [`/loop-it --pr`](./skills/loop-it/SKILL.md) | [`/loop-it`](./skills/loop-it/SKILL.md) | Push and open one batch PR/MR |
| [`/loop-it --ship`](./skills/loop-it/SKILL.md) | [`/loop-it`](./skills/loop-it/SKILL.md) | Deliver one reviewed batch through merge |
| [`/graph --pr`](./skills/graph/SKILL.md) | [`/graph`](./skills/graph/SKILL.md) | Push and open one batch PR/MR |
| [`/graph --ship`](./skills/graph/SKILL.md) | [`/graph`](./skills/graph/SKILL.md) | Deliver one reviewed batch through merge |
| [`/review-it --adversarial`](./skills/review-it/SKILL.md) | [`/review-it`](./skills/review-it/SKILL.md) | Adversarial Proof-by-Run using repro scripts and property-based/fuzz probes |
| [`/review-it --strict`](./skills/review-it/references/formal-gate.md) | [`/review-it`](./skills/review-it/SKILL.md) | Strict formal acceptance gate with bidirectional traceability and risk log |
| [`/smell --audit`](./skills/smell/references/audit-trajectory.md) | [`/smell`](./skills/smell/SKILL.md) | Trajectory & Say-Do Gap audit: git habits, broken promises, and 6-month churn x coupling risk |
| [`/verify-it (Mode A / Mode B)`](./skills/verify-it/SKILL.md) | [`/verify-it`](./skills/verify-it/SKILL.md) | Mode A (Generate `verify-<app>`) vs. Mode B (Maintain & audit live against source) |
| [`/understand --base / --out / --reset`](./skills/understand/SKILL.md) | [`/understand`](./skills/understand/SKILL.md) | Override diff base (`--base`), output directory (`--out`), or discard cached annotations (`--reset`) |
<!-- SKILLS:END -->

## Superman Mode (`/superman`)

Superman mode packages five extreme engineering mandates into one on-demand skill. Invoke `/superman` for focused overhaul sprints or deliberate above-baseline polish; the skill itself contains only these five rules:

1. Improve the performance of project-related code by 100x.
2. Delete half the code while keeping every feature.
3. Find all potential edge cases and logic flaws.
4. Assume unlimited time and re-examine the entire technical approach of the project.
5. Re-polish the project to the standard of a top engineer.

## Engineering Guardrails

- Regenerate README skill tables and bilingual HTML site from `SKILL.md` frontmatter: `python3 scripts/generate_docs.py`
- Validate frontmatter, line budgets (`<= 160` lines per `SKILL.md`), reference links, scripts, and doc sync: `python3 scripts/validate.py`
- Edit helpers in `scripts/workflow/`, sync with `python3 scripts/sync_skill_scripts.py`, then run `python3 evals/run.py` offline (Python 3.11+).

## Documentation

Full bilingual guide: [docs/index.html](docs/index.html) ([English](docs/index_en.html) · [简体中文](docs/index_cn.html))

## License

MIT
