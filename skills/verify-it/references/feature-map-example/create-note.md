# Create a note

Create note lets a user save a titled note from the browser or CLI, discard an unfinished draft, and confirm persistence from a second user-facing view.

## Sub-features

- `create-open` opens a blank editor from each browser entry point.
- `create-save` persists a title and body.
- `create-cancel` discards an unfinished browser draft.
- `create-cli` creates the same note shape from the terminal.

## How to get to it (user POV)

- Click the `New note` button in the browser toolbar.
- Press `n` in the browser while focus is outside an editable field.
- Run `notes create --title <title> --body <body>` in a terminal.

## Driving it with app-harness

Preconditions:

- App is healthy at `http://127.0.0.1:4173`.
- No note titled `Release checklist` exists.
- `doctor` confirms the expected URL and disposable data directory.

- **Open editor.** Click `New note` (`app-harness browser click --role button --name "New note"`). Form `Note editor` appears with focus in `Title`.
- **Enter content.** Fill `Title` with `Release checklist` and `Body` with `Tag and publish`. The `Save note` button becomes enabled.
- **Save note.** Click `Save note`. Status `Note saved` appears and heading reads `Release checklist`.
- **Confirm persistence.** Navigate back to `All notes` and reopen `Release checklist`. Both saved fields render accurately.
- **Cancel draft.** Open `New note`, type `Discard me`, and click `Cancel`. `All notes` returns with no `Discard me` entry.
- **CLI entry.** Run `notes create --title "CLI note" --body "Created from terminal" --format json`. Exit code is `0` and stdout includes the new note ID and title.
- **Proof.** Capture accessibility snapshot (`artifacts/create-note/list.aria.txt`) and screenshot (`artifacts/create-note/list.png`) showing both `Release checklist` and `CLI note`.

## Gotchas

- Pressing `n` while an input has focus types the letter instead of opening a new editor.
- Titles are trimmed on save; assert the rendered title rather than the raw input value.
- A save toast alone is insufficient proof — always reopen the note from the list.
- Remove test records during fixture cleanup while keeping proof artifacts intact.
