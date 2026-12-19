# Goal Workflow Contract (Local Markdown)

```yaml
---
version: 1
repository:
  default_branch: main
tracker:
  type: local
  host: null
  issues_dir: .goal-workflow/issues
checks:
  build: "none"
  typecheck: "none"
  lint: "none"
  test: "<command>"
domain:
  glossary: GLOSSARY.md
  adr: docs/adr/
execution:
  concurrency: 1
  max_retries: 2
review:
  independent: true
  max_rounds: 2
delivery:
  auto_merge: false
  auto_close: false
verification:
  skills: []
---
```

## Contract Rules

- `tracker.issues_dir` is the root for every feature folder.
- `delivery.auto_merge` and `delivery.auto_close` default to `false`; use these opt-ins only for bare `/ship-it`. Explicit actions replace both defaults. Commenting and deletion require separate permission.
- Record generated verification skills in `verification.skills` and add a short `## Verification Skills` section under the contract.

## Local Issue Layout

One folder per feature avoids merge/edit races. Each ticket is `.goal-workflow/issues/<feature-slug>/NN-<slug>.md`, and its namespaced ID is `<feature-slug>/NN` so two features can both start at `01` without colliding.

```markdown
---
id: <feature-slug>/NN
title: <Behaviour title>
status: open
priority: high
depends_on:
  - <feature-slug>/NN
soft_order:
  - <feature-slug>/NN
requirement_ids:
  - FR-001
  - US-001
---

# NN: <Behaviour title>

## Description
<End-to-end behaviour and rationale>

## Demo path
<Single concrete observation showing it works>

## Acceptance Criteria
- [ ] AC-01: <Falsifiable criterion that fails at base commit>

## Summary
<Filled only after integration/shipping>
```

## Canonical Fields

- `status`: `open | blocked | in_progress | approved | integrated | shipped | skipped | failed`.
- Map Local `open` to runner `pending` and back. Use the runner checkpoint for unfinished transitions. Verify commit ancestry before trusting an integrated ticket.
- `depends_on`: hard correctness prerequisites. Empty list means none; never infer blockers from filename order.
- `soft_order`: optional scheduling hints that reduce likely conflicts. They do not block execution.
- `integrated` means merged into the feature integration branch; `shipped` means merged/delivered to the default branch.
- **Frontier query:** `status: open` issues whose every `depends_on` ID is `integrated` or `shipped`.
- **Closing:** set `status: shipped` only after delivery and explicit closure permission. Fill `## Summary` only with separate comment permission. For integration-only runs use `status: integrated` and keep the Issue open.
