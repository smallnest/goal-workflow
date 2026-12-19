---
name: understand
description: "Turn fresh AI-generated git changes into an interactive, two-column HTML review webpage (changed file tree + highlighted diff + requirement/explanation side rail with optional pseudocode & call-tree views). Triggers on: /understand, explain changes, 解释一下新生成的代码, 看看这次变更."
user-invocable: true
---

# understand — Interactive Code Change Reviewer

Scan uncommitted/branch changes and generate a `.understand/report.html` review webpage (single HTML output; Prism.js syntax highlighting loads via CDN and degrades to plain monospace offline) with a changed-file tree on the left, diff in the center, and requirement + plain-language explanation cards (with optional `pseudocode` and `callTree` toggles) on the right.

Write explanations and requirements in the user's language (defaulting to Chinese for Chinese requests). Do not modify business code.

## Step 1: Scan Changes

Run from the repository root (`SKILL_DIR` = folder containing this `SKILL.md`):

```bash
python3 "$SKILL_DIR/understand.py" scan
```

- Defaults to merge-base against main/master (pass `--base <ref>` to narrow, `--out <dir>` to override `.understand/`, `--reset` to discard prior annotations).
- Covers committed (`base..HEAD`), staged, unstaged, and untracked files. The printed JSON records `scope.baseSha`, `scope.headSha`, `scope.diffHash`, `scope.layers` and `scope.snapshotHash`. Re-running `scan` increments the snapshot while merging new/removed files into `.understand/annotations.json` and preserving existing annotations.
- Read the printed JSON (`paths`, line counts, scope identity, `.understand/data.json`, `.understand/annotations.json`). If empty, tell the user there are no changes and stop.

## Step 2: Read Diffs & Fill `.understand/annotations.json`

Read the changed files + surrounding context, trace each change's unit requirement from commit messages, `tasks/prd-*.md`, `tasks/spec-*.md`, or code comments. If no documented requirement exists, state the inferred intent and set `"inferred": true`.

Populate `.understand/annotations.json` (preserving each `(layer, path)` pair from `scan`, even when the same path appears twice), focusing 1–5 annotations per key file on non-obvious logic, edge cases, concurrency, transactions, and boundary pitfalls:

```json
{
  "title": "本次变更的一句话主题",
  "summary": "整体做了什么、为什么（2~4 句，可用 **加粗** 与 `代码`）",
  "files": [
    {
      "layer": "staged",
      "path": "src/orders/pricing.ts",
      "summary": "这个文件改了什么、为何改（1~3 句）",
      "annotations": [
        {
          "side": "new",
          "start": 42,
          "end": 55,
          "requirement": "折扣上限需在税前校验并保持幂等",
          "explanation": "把折扣裁剪提前到税额计算之前，避免跨币种舍入导致应付金额出现负值。",
          "pseudocode": "applyDiscount(subtotal, coupon)\n  capped = min(coupon.amount, subtotal)\n  return roundCurrency(subtotal - capped)",
          "callTree": "checkoutOrder\n  calculatePricing\n    applyDiscount\n    computeTax",
          "inferred": false
        }
      ]
    }
  ]
}
```

- `side`: `"new"` (new/context line numbers) or `"old"` (deleted lines) from `data.json`. Exact file line numbers are required for click-to-scroll anchoring.
- `pseudocode` / `callTree`: optional; include only for non-trivial branching, state machines, or deep call chains.

## Step 3: Render & Open

```bash
python3 "$SKILL_DIR/understand.py" render
open .understand/report.html   # Linux: xdg-open
```

If `render` reports `snapshot changed since scan`, run `scan` again, review newly added or removed files, and update annotations before rendering. If it reports annotation anchor warnings, fix those `side`/`start`/`end` values in `.understand/annotations.json` and re-run `render` so click-to-scroll anchors work.

Remind the user that `.understand/` is a generated artifact (already safe to keep in `.gitignore` or clean up) and summarize the core changes and notable risks.
