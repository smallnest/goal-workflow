---
name: review-it
description: "Independent two-axis review on a pinned Git snapshot: Standards and Spec checked by fresh reviewers, with exact staged/unstaged/untracked scope, optional adversarial proof-by-run, and strict traceability. Triggers on: /review-it, code review, autoreview, 代码评审, 审查代码, 对抗审查, 双轴审查."
user-invocable: true
---

# review-it — Independent Two-Axis Review on a Pinned Snapshot

Review code without editing it. The coding context must never approve its own work. Every verdict binds to an exact Git snapshot so code changes after review invalidate the verdict.

## Verification records

Before citing a passing record, run `python3 "$SKILL_DIR/scripts/evidence.py" <record.json> --require <id>` from the tested repository root (`SKILL_DIR` is this skill directory). Repeat `--require` for each expected check from the contract and acceptance criteria. Reject nonzero exits. Report failed or missing observations as unverified and rerun checks when possible. A valid record cannot replace independent review.

## Step 1: Pin Target & Snapshot

1. Read `docs/agents/workflow.md` (if present), repository standards (`CLAUDE.md`, `AGENTS.md`, `CODING_STANDARDS.md`, `CONTRIBUTING.md`), and the source specification.
2. Resolve the review base in this order: explicit target/PR/MR base, `<default_branch>`, then `HEAD`. Use the merge-base for branch review. Never assume `<base>` is an ancestor of the review tip.
3. Build a snapshot manifest with the bundled helper (`SKILL_DIR` is this skill's directory):
   ```bash
   python3 "$SKILL_DIR/scripts/review_scope.py" --base <base-ref>
   ```
   Pass `--worktree-only` when only uncommitted work is in scope. The helper records committed branch work, staged edits, and unstaged edits as separate layers, and hashes untracked files. Inspect each layer separately with `git diff <base_sha> HEAD`, `git diff --cached HEAD`, and `git diff`. Opposing changes can cancel in a combined diff.
4. Save the returned JSON to a temporary file outside the repository and pass its path to every reviewer. The manifest records `base_sha`, `head_sha`, `diff_sha256`, `layer_hashes`, `index_tree`, `untracked` (type, mode and digest), and `snapshot_hash`.
5. Resolve referenced sources: linked Issue/PR body, `tasks/prd-*.md`, `tasks/spec-*.md`, `.goal-workflow/issues/`, and matching `tasks/verification/*.json` when its commit matches the snapshot. If the manifest has no diff and no untracked files, report `no reviewable changes` and stop.

## Step 2: Independent Two-Axis Review

Spawn **fresh read-only review contexts** that did not implement the change. Do not let either reviewer edit code. Run configured tests/static checks in a separate verifier context or directly, capturing exact commands, exit codes, and output.

- **Standards reviewer:** check documented repo rules and Fowler baseline smells (*Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest*). Cite the rule or principle and exact changed lines. Skip anything linters/CI already enforce.
- **Spec reviewer:** compare the snapshot with the Issue/PRD/SPEC. Find missing or partial requirements, contradicting behavior, and scope creep. Cite the requirement ID and source line. If no spec exists, report `no spec available`.
- **Independent verification:** rerun the configured checks relevant to the change and confirm test evidence is current. Do not accept the implementer's self-reported result as independent proof.

Report `## Standards` and `## Spec` separately. Never merge, average, or rerank the two axes, so clean style cannot hide missing behavior. Verify every finding against real code paths and dependency types; drop speculative concerns.

## Step 3: Findings, Severity & Disposition

Every finding must include:

- Severity: `BLOCKER` (correctness, security, data loss, broken requirement), `MAJOR` (material design or maintenance risk), or `MINOR` (local improvement).
- Exact file/line or requirement reference, expected vs actual behavior, and a concrete repro command/test/output when executable. Mark non-executable concerns as `analysis-only` and lower confidence.
- A supporting rule or requirement ID. Drop speculative issues that cannot be tied to code, evidence, or a spec requirement.

The implementer must not edit code inside the review context. Accepted findings go back to a fresh implementation context, followed by new checks and a new review of the new snapshot. Respect `review.max_rounds`; unresolved blockers remain explicit.

## Step 4: Optional Modes

- **Adversarial Proof-by-Run (`--adversarial` / “try to break this”):** frame intended behavior, then spawn fresh adversary context(s) to break the change and prove every finding with an executed test, repro script, or command. When targeting contract invariants (round-trip, idempotency, state transitions, bounds), prefer temporary property-based or fuzz probes; shrink failures to a minimal deterministic counterexample and turn confirmed bugs into regression tests without adding dependencies. Re-run every claimed repro yourself, drop unproven speculation, and deduplicate shared root causes.
- **Strict Formal Gate (`--strict` / safety-critical):** read [references/formal-gate.md](./references/formal-gate.md) and attach a bidirectional traceability matrix, formal evidence verdicts, problem disposition log, and residual risk register.

## Step 5: Re-check Snapshot & Report

1. Re-run the snapshot helper in check mode against the manifest:
   ```bash
   python3 "$SKILL_DIR/scripts/review_scope.py" --check <manifest.json>
   ```
   If it detects any change, mark the prior verdict invalid and review the new snapshot instead.
2. If independent reviewer contexts are unavailable, output `BLOCKED: independent review`; green tests or self-review do not replace independent sign-off.
3. Report the manifest identity, verification commands/output, `## Standards`, `## Spec`, dispositioned findings, and one verdict:
   - `CLEAN` — no `BLOCKER` or `MAJOR` findings, required checks pass, and snapshot is unchanged.
   - `BLOCKED` — any blocker/major finding, failed verification, stale snapshot, or unavailable independent review.
4. Record the reviewed `head_sha`, `snapshot_hash`, and verdict for `/ship-it`. Any later code or untracked-file change invalidates that approval.
