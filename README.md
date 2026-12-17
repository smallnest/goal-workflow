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
| [`/goal-workflow-setup`](./skills/goal-workflow-setup/SKILL.md) | One-time repo setup: tracker, default branch, build/test/lint commands |
| [`/prd`](./skills/prd/SKILL.md) | Codebase-grounded frontier grilling + domain sharpening -> PRD (`--strict` EARS/DbC) |
| [`/spec`](./skills/spec/SKILL.md) | Unslopped technical SPEC + test seams + rejected alternatives & compatibility |
| [`/to-issues`](./skills/to-issues/SKILL.md) | Vertically-sliced tracer-bullet Issues with blocking edges |
| [`/implement-it`](./skills/implement-it/SKILL.md) | Single-issue seam-first vertical TDD implementation + review handoff |
| [`/loop-it`](./skills/loop-it/SKILL.md) | Checkpointed sequential runner delegating each issue to fresh subagents |
| [`/graph`](./skills/graph/SKILL.md) | Parallel DAG wave runner merging into one integration branch |
| [`/review-it`](./skills/review-it/SKILL.md) | Independent Two-Axis review (Standards vs Spec) + optional Adversarial / `--strict` |
| [`/ship-it`](./skills/ship-it/SKILL.md) | Commit, push, PR/MR (Evidence & Merge Danger), merge, and close Issue |

### Engineering Companions

| Command | Description |
|---------|-------------|
| [`/debug-it`](./skills/debug-it/SKILL.md) | Red-capable loop -> minimise -> falsifiable hypotheses -> root-cause fix |
| [`/verify-it`](./skills/verify-it/SKILL.md) | Generate & maintain project-local `verify-<app>` end-to-end verification skill |
| [`/retro-it`](./skills/retro-it/SKILL.md) | Post-session retrospective encoding guardrails at highest leverage level |
| [`/walkthrough`](./skills/walkthrough/SKILL.md) | Phase-2 walkthrough (plain opening, provenance-labeled proof, HTML) |
| [`/understand`](./skills/understand/SKILL.md) | Turn fresh changes into an interactive diff + explanation webpage |
| [`/code-to-spec`](./skills/code-to-spec/SKILL.md) | Reverse-engineer a grounded SPEC from an existing codebase |
| [`/smell`](./skills/smell/SKILL.md) | Context-validated architecture smells, complexity & optional `--audit` trajectory |
| [`/refactor`](./skills/refactor/SKILL.md) | Small-step Fowler refactoring with characterization tests & counter-pressures |

### Optional Skill Modes

| Mode | Base Skill | When to Use & What It Adds |
|------|------------|----------------------------|
| [`/prd --strict`](./skills/prd/references/formal-spec.md) | [`/prd`](./skills/prd/SKILL.md) | Formal 5-pattern EARS + Design-by-Contract (`Preconditions` / `Postconditions` / `Invariants`) |
| [`/loop-it --ship`](./skills/loop-it/SKILL.md) | [`/loop-it`](./skills/loop-it/SKILL.md) | Opt-in shipping after each reviewed issue (PR/MR + CI + squash merge + close) |
| [`/review-it --adversarial`](./skills/review-it/SKILL.md) | [`/review-it`](./skills/review-it/SKILL.md) | Adversarial Proof-by-Run using repro scripts and property-based/fuzz probes |
| [`/review-it --strict`](./skills/review-it/references/formal-gate.md) | [`/review-it`](./skills/review-it/SKILL.md) | Strict formal acceptance gate with bidirectional traceability and risk log |
| [`/smell --audit`](./skills/smell/references/audit-trajectory.md) | [`/smell`](./skills/smell/SKILL.md) | Trajectory & Say-Do Gap audit: git habits, broken promises, and 6-month churn x coupling risk |
| [`/verify-it (Mode A / Mode B)`](./skills/verify-it/SKILL.md) | [`/verify-it`](./skills/verify-it/SKILL.md) | Mode A (Generate `verify-<app>`) vs. Mode B (Maintain & audit live against source) |
| [`/understand --base / --out / --reset`](./skills/understand/SKILL.md) | [`/understand`](./skills/understand/SKILL.md) | Override diff base (`--base`), output directory (`--out`), or discard cached annotations (`--reset`) |
<!-- SKILLS:END -->

## Engineering Guardrails

- Regenerate README skill tables and bilingual HTML site from `SKILL.md` frontmatter: `python3 scripts/generate_docs.py`
- Validate frontmatter, line budgets (`<= 160` lines per `SKILL.md`), reference links, scripts, and doc sync: `python3 scripts/validate.py`

## Documentation

Full bilingual guide: [docs/index.html](docs/index.html) ([English](docs/index_en.html) · [简体中文](docs/index_cn.html))

## License

MIT
