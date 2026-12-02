# Example Verification Feature Map

This directory is the maintained source for verifying user-facing behavior. Read this index before driving the app, then follow the matching feature file verbatim.

## Baseline preconditions

- Launch the app at `http://127.0.0.1:4173` with an isolated disposable data directory (e.g., `APP_DATA_DIR=/tmp/app-verify-$RUN_ID`).
- Seed baseline fixtures (e.g., `Quarterly plan` and `Grocery list`).
- Run the skill's `Doctor` check and confirm the expected URL, data directory, and build revision.
- Never drive an instance that was not started by this verification run.

## Driving conventions

- Start every recipe from the baseline state unless its preconditions state otherwise.
- Prefer ARIA roles, accessible names, or `data-testid` handles over CSS layout selectors or coordinates.
- Treat quoted names, flags, and commands literally.
- Restore or isolate mutated fixtures after each run; never delete proof artifacts during cleanup.

## Proof and skip reporting

- Capture both the user action and the resulting state, not only the final screen.
- UI proof includes an accessibility/DOM snapshot and screenshot with app identity visible.
- CLI proof includes exact command, stdout, stderr, and exit code.
- Persistence proof includes a read-only second view (reopen, reload, or query) confirming stored state.
- Report unreachable paths with the attempted command and unmet prerequisite — never mark a skipped path as verified via another route.

## Feature entry contract

Each feature file starts with an H1 title and one short paragraph describing the user-visible behavior, followed by **exact four H2 sections** in this order:

1. `## Sub-features` — short IDs and one-line behavior descriptions.
2. `## How to get to it (user POV)` — every user entry point (buttons, shortcuts, CLI subcommands).
3. `## Driving it with <harness>` — starts with `Preconditions:`, then bold-labeled steps pairing action, exact command, and observable result.
4. `## Gotchas` — traps that invalidate or mislead a verification run.

## Features

- [Create a note](./create-note.md) covers browser and CLI creation, cancellation, persistence, and cleanup.
