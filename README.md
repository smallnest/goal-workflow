# goal-workflow

English | [简体中文](./README_CN.md)

An AI-driven development workflow — from PRD to shipped code, all within Claude Code.

```
/prd  →  /prd-to-spec (optional)  →  /to-issues  →  /loop-it (→ /goal → /review-it → /walkthrough → /ship-it)×N
```

<p align="center">
  <img src="docs/workflow.png" alt="Goal Workflow Infographic" width="800">
</p>

## Installation

```bash
npx skills add smallnest/goal-workflow
```

## Skills

| Command | Description |
|---------|-------------|
| `/prd` | Generate PRD (requirements document) |
| `/prd-to-spec` | Transform PRD into technical SPEC (optional) |
| `/to-design` | Generate a design proposal from a PRD (Go-proposal style) |
| `/to-issues` | Decompose PRD/SPEC into Issues and create tickets |
| `/loop-it` | Batch-implement all open Issues with checkpoint/resume |
| `/graph` | Turn a task/PRD into a dependency graph and implement nodes in parallel |
| `/goal` | Implement an Issue end-to-end (Claude Code built-in) |
| `/review-it` | Automated code review with two-axis (Standards vs Spec), adversarial proof-by-run, and author assessment modes |
| `/understand` | Turn fresh (AI-generated) changes into an interactive review webpage |
| `/ship-it` | Commit, PR (with Before/After Evidence & Merge Danger), merge, and close the Issue |
| `/walkthrough` | Phase-2 walkthrough: change summary, verification proof, visual evidence, review gate |
| `/debug-it` | Disciplined bug diagnosis & root-cause fixing (tight feedback loop → minimise → hypotheses → proof) |
| `/retro-it` | Post-session retrospective & structural mistake prevention (architecture/types/lint before docs) |
| `/verify-it` | Generate & maintain a project-local `verify-<app>` skill with a live-tested feature map |
| `/humanize-it` | Remove AI traces from documents |
| `/article-icons` | Illustrate an article with inline SVG icons |
| `/listenhub-tts` | Text-to-speech via ListenHub |
| `/insight-diagram` | Generate UML and architecture diagrams |
| `/design-it` | Turn a requirement into a self-contained HTML design document |
| `/code-to-spec` | Reverse-engineer SPEC from existing projects |
| `/refactor` | Expert code refactoring (Fowler catalog) |
| `/modern-go` | Modernize Go code (35+ gofix-style rules) |
| `/smell` | Detect architecture anti-patterns, shallow modules, code smells, and complexity hotspots |

## Documentation

Full usage guide: [docs/index.html](docs/index.html)

## License

MIT