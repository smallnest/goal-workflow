---
name: walkthrough
description: "Generate a Phase-2 Walkthrough artifact (walkthrough.md + self-contained HTML with TOC sidebar) once implementation and verification are complete: plain-language opening, Change Summary, provenance-labeled Verification Steps, Visual Proof, and Review Gate. Triggers on: /walkthrough, walkthrough, Phase 2 walkthrough, 生成 walkthrough, 生成走查文档."
user-invocable: true
---

# walkthrough — Phase 2: The Walkthrough Plan

Produce a verifiable closeout document (`tasks/walkthrough-<feature>.md` + `tasks/walkthrough-<feature>.html`) after `/implement-it` and `/review-it`, before `/ship-it`.

## Verification records

Before citing a passing record, run `python3 "$SKILL_DIR/scripts/evidence.py" <record.json> --require <id>` from the tested repository root (`SKILL_DIR` is this skill directory). Repeat `--require` for each expected check from the contract and acceptance criteria. Reject nonzero exits. Report failed or missing observations as unverified and rerun checks when possible. A valid record cannot replace independent review.

## Workflow

1. **Scope & Repos:** determine the Issue/feature/branch and every repo spanned. (Multi-repo changes need one file list, verification block, and branch state per repo, plus an explicit *"must merge together"* warning.)
2. **先说人话 / Plain-Language Opening (Required First Section):**
   - A PM/QA or future reader must understand what changed from this section alone.
   - **Never open with code identifiers** (`dryRun`, `PriorityResolver`). Explain the user-visible before/after and 2–3 plain-language reasons first; add a brief **Glossary** table only for unavoidable internal terms or confusable concept pairs.
3. **Change Summary:** technical bullets, key files/APIs/modules, and link to Issue/PRD/SPEC.
4. **Verification Steps & Acceptance Evidence Index (Provenance-Labeled):**
   - Run terminal tests, builds, lints, and (for UI) headless browser flows; paste exact commands, outputs, and any workaround (`--offline`, narrowed filter, cache bypass) needed to run them.
   - Build an **Acceptance Evidence Index** mapping every acceptance criterion/requirement ID to its check command, observed result, and artifact path or explicit unverified note. Consume matching `tasks/verification/*.json` evidence when its `head_sha` matches the tested code; never treat stale or commit-mismatched evidence as current proof.
   - Label every claim: **`已实测`** (executed with output), **`代码推断`** (read from code/tests, not executed), or **`未验证`** (not verified in this environment — state what is missing). Never pass inferred/unverified claims off as tested.
   - If the broader suite is red, trace each failure to its last-touching commit (`hash` + ancestor of base?) — never hand-wave as *"unrelated"*.
5. **Visual Proof:** embed 2–4 focused before→action→after screenshots (base64 data URIs or `tasks/*.png`), or explicitly write `None — backend/CLI only`.
6. **Review Gate:** `git status` / `git diff --stat HEAD`, high-risk notes, **deploy-order prerequisites with blast radius** for any migration/DDL/config/flag, draft PR body, and merge checklist.
7. **Save & Render HTML (Mandatory):**
   Use the template in [references/template.md](./references/template.md), save to `tasks/walkthrough-<feature>.md`, then render the self-contained HTML (`SKILL_DIR` = folder holding this `SKILL.md`):
   ```bash
   python3 "$SKILL_DIR/scripts/md2html.py" tasks/walkthrough-<feature>.md
   ```
   *(Re-run after every edit to `.md`. Works with zero third-party dependencies via its built-in stdlib renderer, and uses Python `markdown` automatically when installed.)*

## Guardrails

- Empty `git diff` → report honestly; never fabricate a walkthrough.
- Every in-scope acceptance criterion appears in the evidence index with a result, command/artifact, or explicit unverified reason.
- Evidence from another commit is stale and must be rerun or labeled `未验证`.
- Public/shared destination → scrub internal class/table/host names and commit hashes from examples.
- Typical flow: `/implement-it → /review-it → /walkthrough → /ship-it`.
