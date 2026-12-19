# Verification Evidence Record

Write machine-readable proof to `tasks/verification/<slug>.json`. Use a unique run slug. Keep generated records and artifacts outside the reviewed diff. If the output path is tracked or unignored, mirror this layout in an external run directory and pass its absolute path to consumers. Never overwrite tracked evidence or silently change ignore rules.

## Schema

```json
{
  "version": 1,
  "target": "issue-42",
  "app": "checkout",
  "generated_at": "2026-06-09T10:15:00Z",
  "source": {
    "head_sha": "abc1234",
    "worktree": "clean"
  },
  "status": "passed",
  "checks": [
    {
      "id": "AC-01",
      "requirement": "FR-001",
      "kind": "browser",
      "command": "npx playwright test tests/checkout.spec.ts",
      "status": "passed",
      "exit_code": 0,
      "observed": "Order summary shows $42.00 and persisted order status is paid",
      "artifact": "tasks/verification/artifacts/checkout-42.png"
    }
  ],
  "unverified": []
}
```

## Rules

- `source.head_sha` identifies the tested commit. A dirty worktree must be explicit and cannot be reused as proof for a later commit.
- `status` values: `passed | failed | blocked`. A reusable `passed` record requires every listed and expected check to pass, a clean matching HEAD and an empty `unverified` list. Keep other records for diagnostics.
- Check `kind` values: `command | browser | api | terminal | manual | analysis`.
- Check `status` values: `passed | failed | blocked | not_run`.
- `observed` records the actual result; `artifact` points to surviving evidence when one exists.
- List missing prerequisites, skipped features, and unverified claims under `unverified`. Never omit a failed check from the file.
- Consumers (`review-it`, `walkthrough`, `ship-it`) must reject evidence when its `head_sha` does not match the target snapshot, or when a required check is failed/blocked/not_run.

Use full Git SHAs and ISO timestamps. Set `command` and `exit_code` to null together for manual or analysis observations without commands. Otherwise record a nonempty command and an integer exit code. Passing commands require zero. Artifact paths are absolute or relative to the tested repository root. Use unique check IDs. The validator checks consistency and file existence. It cannot authenticate reported observations.
