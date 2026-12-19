---
name: goal
description: "Route a development goal to planning, debugging, implementation or batch recovery. Use /goal when the user wants workflow selection, --plan, --execute, --resume or --status."
user-invocable: true
---

# Goal router

Read the request, repository contract and relevant artifacts. Select one next skill and explain the choice in one sentence. Pass the original goal, constraints, source paths, tracker IDs, acceptance criteria and explicit permissions. Keep the user's language. Respect a directly requested skill.

- `--status` is read-only. Run `python3 "$SKILL_DIR/scripts/state.py" <checkpoint> --status` for each existing `.loop-state.json` and `.graph_state` from the repository root. `SKILL_DIR` is this skill directory. Treat `reconcile` as unverified state. Report progress, discrepancies, blockers and next phase. Do not resume or write files.
- `--resume` selects `/loop-it` or `/graph` from the matching checkpoint. Let that runner validate and reconcile it. If both match, ask which run. If neither exists, report that and stop. Never infer delivery permission.
- `--plan` limits work to planning. Route unclear outcomes to `/prd`, settled requirements to `/spec` and a ready design needing decomposition to `/to-issues` in draft-only mode. Keep drafts in chat unless saving is authorized. Do not publish Issues or change code.
- `--execute` routes a reproducible failure to `/debug-it`, one bounded change to `/implement-it`, coupled tickets to `/loop-it` and independent parallel work to `/graph`. Preserve the runner's approval and review rules. If acceptance is unclear, start with planning.

With no flag use explicit intent, otherwise default to planning. For conflicting flags prefer read-only status or clarify before mutation. Forward `--lite` or `--strict` when applicable. If a selected skill is unavailable, name the missing skill and stop. Never expand write permissions or implement the downstream workflow here.
