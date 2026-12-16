# Goal Workflow Contract (Local Markdown)

## Repository Contract

- **Tracker:** `local`
- **Issues directory:** `.goal-workflow/issues/<feature-slug>/`
- **Default branch:** `<main|master>`
- **Build:** `<command or none>`
- **Typecheck:** `<command or none>`
- **Lint:** `<command or none>`
- **Test:** `<command>`
- **Domain docs:** `GLOSSARY.md`, `docs/adr/` (if present)

## Local Issue Layout

One folder per feature avoids merge/edit races. Each ticket is a zero-padded file in dependency order: `.goal-workflow/issues/<feature-slug>/NN-<slug>.md`.

```markdown
# NN: <Behaviour title>

## Description
<End-to-end behaviour and rationale>

## Demo path
<Single concrete observation showing it works>

## Acceptance Criteria
- [ ] <Falsifiable criterion that fails at base commit>

## Blocked by
None | #NN, #NN

## Status
open | in_progress | done | skipped | blocked

## Priority
high | medium | low
```

- **Frontier query:** files with `## Status` = `open` whose `## Blocked by` tickets are all `done`.
- **Closing:** update `## Status` to `done` and append a `## Summary` section when merged/committed.
