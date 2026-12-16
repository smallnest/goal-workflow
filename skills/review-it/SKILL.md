---
name: review-it
description: "Code review closeout and acceptance gate for Claude Code, Codex, OpenCode, DeepSeek TUI, and Antigravity CLI: local dirty changes, branch vs main, parallel tests, two-axis review (Standards vs Spec), optional adversarial proof-by-run mode, optional author assessment, bidirectional traceability, and formal verification."
---

# CC Review

Run automated code review as a closeout check before committing or shipping. Works across multiple AI coding agents.

Use when:
- user asks for code review / review-it / autoreview
- after non-trivial code edits, before final/commit/ship
- reviewing a local branch or PR branch after fixes

## Supported Agents

| Agent | Review Command | Notes |
|-------|---------------|-------|
| Claude Code | `/review` | Built-in, works on uncommitted changes or diff |
| Codex | `codex review` | Pass diff file or let it auto-detect |
| OpenCode | `/review` | Same as Claude Code |
| DeepSeek TUI | `/review` or manual diff review | Pass diff content for analysis |
| Antigravity CLI | `/code-review` | Built-in slash command, auto-detects diff |

## Contract

- Treat review output as advisory. Never blindly apply it.
- Verify every finding by reading the real code path and adjacent files.
- Read dependency docs/source/types when the finding depends on external behavior.
- Reject unrealistic edge cases, speculative risks, broad rewrites, and fixes that over-complicate the codebase.
- Prefer small fixes at the right ownership boundary; no refactor unless it clearly improves the bug class.
- Keep going until review returns no accepted/actionable findings.
- If a review-triggered fix changes code, rerun focused tests and rerun review.
- Stop as soon as the review comes back clean with no actionable findings.
- If rejecting a finding as intentional/not worth fixing, add a brief inline code comment only when it explains a real invariant or ownership decision that future reviewers should know.
- Do not push just to review. Push only when the user requested push/ship/PR update.

## 验收与交付门 (Acceptance & Delivery Gate)

Model this review on the acceptance phase of the aviation standard DO-178C (借用航空适航标准 DO-178C 的验收交付阶段). DO-178C closes a software change with two disciplines. Apply both to every review:

1. **双向追溯 (Bidirectional Traceability)** — every requirement traces to code and to verification. Every code change traces back to a requirement or an explicit rationale. Nothing is orphaned.
2. **形式化验证 (Formal Verification)** — every verdict carries evidence. A finding must be reproducible or precisely argued. A clean verdict must be backed by tests or proofs, not by "it looks fine."

A clean review means the acceptance criteria are met with evidence. It is not "no findings were reported."

### Acceptance Criteria

State the acceptance criteria before review. Defaults:

| # | Criterion | Evidence |
|---|-----------|----------|
| 1 | Every requirement is implemented | Trace to code in the diff |
| 2 | Every implemented behavior is verified | Test or proof per behavior |
| 3 | No orphan changes | Every change traces to a requirement or rationale |
| 4 | Every finding is dispositioned | Problem report log (corrected / deferred / rejected, with reason) |
| 5 | Residual risk is documented | Risk register in the final report |

A change fails the gate if any criterion is unmet. Do not ship past an unmet criterion without an explicit, user-approved waiver.

## 双向追溯 (Bidirectional Traceability)

Borrowed from DO-178C traceability objectives. Build a trace matrix for the change:

`Requirement` (task, issue, or commit intent) ↔ `Code` (files / functions) ↔ `Verification` (test or proof)

### Forward trace (前向追溯)

For each requirement in scope:

- Does code implement it? If not → finding **unimplemented requirement**.
- Does a test or proof verify it? If not → finding **unverified requirement**.

### Backward trace (后向追溯)

For each changed file, function, or behavior:

- Which requirement asked for it? If none → finding **orphan change** (speculative scope, dead code, accidental edit).
- Does a test or proof cover it? If not → finding **untested behavior**.

The change passes only when both directions are complete and correct. Report the matrix in the final report:

| Requirement | Code | Verification | Status |
|-------------|------|--------------|--------|
| REQ-1: ... | `pkg/foo.go:12-40` | `TestFoo` | ✅ |
| REQ-2: ... | — | — | ⚠️ no code |

## 形式化验证 (Formal Verification)

Borrowed from DO-178C verification objectives and formal-methods practice. Opinion is not evidence.

For every suspected issue, supply one of these:

1. **Executable proof (preferred)** — a minimal test or script that reproduces the issue, actually run. "This may break when X" is not a finding. "This breaks when X (see repro test)" is.
2. **Precise argument** — where a repro is impractical (concurrency, cross-module state), give a step-by-step logical argument with exact inputs, states, and control flow.
3. **Tool verdict** — run a deterministic verifier and treat its output as evidence: type checker, linter, static analyzer, property test, `go vet`, `tsc --noEmit`. Read the verdict in context before accepting it.

Reject:

- Speculative risks with no concrete input scenario.
- Findings the reviewer cannot demonstrate or precisely argue.
- Clean verdicts without verification evidence.

The gate closes only when every behavior is verified and every finding is fixed with proof or rejected with a precise reason.

## Review Focus

请 review 当前 diff。不要只看语法和明显 bug，请重点检查以下维度，最后按严重程度排序：

1. **隐藏副作用 (Hidden Side Effects)** — 变更是否在非显而易见的地方产生级联影响？是否修改了共享状态、全局变量、或外部依赖的行为？
2. **破坏兼容性 (Breaking Compatibility)** — 是否改变了 API 签名、数据结构、配置文件格式、或命令行接口？现有调用方是否会受影响？
3. **边界情况 (Edge Cases)** — null/空值/空集合、极大/极小值、并发/竞态条件、异常路径是否被正确处理？
4. **性能风险 (Performance Risks)** — 是否引入了不必要的循环嵌套、N+1 查询、大对象分配、阻塞 I/O、或锁竞争？
5. **安全风险 (Security Risks)** — 是否存在注入、越权、敏感信息泄露、不安全的反序列化、或依赖版本漏洞？
6. **命名误导 (Naming Misleading)** — 变量/函数/类型名称是否与实际行为不一致？是否存在名不副实或语义模糊的命名？
7. **测试不足 (Insufficient Testing)** — 关键路径、边界条件、错误处理是否缺少测试覆盖？现有测试是否真正验证了期望行为？
8. **未来维护成本 (Future Maintenance Cost)** — 是否引入了不必要的抽象、重复代码、隐式耦合、或难以追踪的控制流？后来者是否容易理解和修改？
9. **追溯缺口 (Traceability Gaps)** — 是否存在"孤儿变更"（没有需求/意图支撑的改动）？是否有需求已实现但缺少对应测试或证明？测试是否真正验证了期望行为，还是空转？
10. **验证证据不足 (Insufficient Verification Evidence)** — 每个可疑点是否有可复现的证据（失败用例、精确输入、工具输出）？还是仅凭"看起来有问题"？能复现的才算发现，不能复现的只能算猜测。

## Pick Target

### Claude Code / OpenCode / DeepSeek TUI

Dirty local work (default — `/review` works on uncommitted changes):

```
/review
```

Branch/PR work — review all changes against base:

First generate a diff, then review it:

```bash
git diff origin/main...HEAD > /tmp/review-it.diff
```

Then review the diff file with a focused prompt:

```
/review the changes in /tmp/review-it.diff against origin/main
```

If an open PR exists, use its actual base:

```bash
base=$(gh pr view --json baseRefName --jq .baseRefName)
git diff "origin/$base"...HEAD > /tmp/review-it.diff
```

On GitLab (including self-hosted), use `glab` for MR base detection:

```bash
glab auth status --hostname {host}   # self-hosted only
glab mr view --output json           # target_branch of the current branch's MR
```

### Antigravity CLI (`agy`)

Dirty local work:

```
/code-review
```

Branch/PR work — review all changes against base:

```bash
git diff origin/main...HEAD > /tmp/review-it.diff
```

Then pass the diff to the review command:

```
/code-review the changes in /tmp/review-it.diff against origin/main
```

If an open PR exists, use its actual base:

```bash
base=$(gh pr view --json baseRefName --jq .baseRefName)
git diff "origin/$base"...HEAD > /tmp/review-it.diff
```

### Codex

```bash
# Review uncommitted changes
codex review

# Review branch diff
git diff origin/main...HEAD > /tmp/review-it.diff
codex review /tmp/review-it.diff
```

## Parallel Closeout

Format first if formatting can change line locations. Then it's OK to run tests and review in parallel:

```bash
scripts/review-it --parallel-tests "<focused test command>" --verify "<static verification command>"
```

`--verify` runs a deterministic verifier (type checker, linter, static analyzer) in parallel with tests and captures its output as formal-verification evidence for the acceptance gate. Examples: `go vet ./...`, `golangci-lint run`, `tsc --noEmit`, `npx semgrep`.

Tradeoff: tests may force code changes that stale the review. If tests or review lead to code edits, rerun the affected tests and rerun review until no accepted/actionable findings remain.

## Uncommitted vs Branch Review

Choose the right mode:

- **Uncommitted changes** (staged/unstaged): use `/review` directly (Antigravity: `/code-review`, Codex: `codex review`)
- **Committed, not pushed**: use `git diff origin/main...HEAD` + review
- **Pushed/PR**: same as committed, against the PR base
- **Clean working tree**: skip review if there's truly nothing to review

## Helper

Bundled helper script for parallel test + review orchestration:

```bash
~/.claude/skills/review-it/scripts/review-it --help
```

The helper:
- Detects which agent is running (Claude Code, Antigravity CLI, Codex) via `--agent auto`
- Detects whether to use uncommitted review or branch diff review
- For branch mode: generates diff against `origin/main` (or PR/MR base; `gh` on GitHub, `glab` on GitLab, including self-hosted), then triggers review
- Supports `--parallel-tests` for concurrent test + review execution
- Supports `--verify` for a concurrent deterministic static-verification command (acceptance evidence)
- Supports `--dry-run` for checking what command would be used
- Prints `review-it clean: no accepted/actionable findings reported` when review is clean

## Two-Axis Review (Standards vs. Spec)

When reviewing a branch, PR, or non-trivial feature change (especially when a spec/issue exists), run two **independent parallel sub-agents** with fresh context windows so neither axis masks the other:

- **Why two axes:** Code that follows every style convention but misses a requirement is **Standards pass / Spec fail**; code that fulfills the ticket while violating repo conventions is **Spec pass / Standards fail**. Report them separately rather than merging or reranking across axes.

1. **Pin the diff target:** Verify the fixed point (`git rev-parse <base>`) and ensure `git diff <base>...HEAD` (or uncommitted diff) is non-empty before spawning sub-agents.
2. **Locate sources:**
   - **Standards sources:** `CLAUDE.md`, `AGENTS.md`, `CODING_STANDARDS.md`, `CONTRIBUTING.md`, plus a fallback **Fowler Smell Baseline** (*Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest*). Documented repo standards always override the baseline; baseline smells are judgment calls; skip anything linters/CI already enforce.
   - **Spec source:** Linked Issue (`#N` in commits/branch), PR body, or `tasks/prd-*.md` / `tasks/spec-*.md`. If no spec exists, skip the Spec sub-agent and note `"no spec available"`.
3. **Run in parallel & aggregate:**
   - **Standards sub-agent:** Reports per-file/hunk (a) documented standard breaches (citing file + rule) and (b) baseline smells (naming smell + quoting hunk), distinguishing hard violations from judgment calls.
   - **Spec sub-agent:** Reports (a) missing/partial requirements, (b) unasked scope creep, and (c) behavior that contradicts the spec (quoting spec lines).
   - Output under separate `## Standards` and `## Spec` headings with a one-line count + worst item *within each axis*.

## Adversarial Mode (Proof-by-Run)

Activate when the user requests adversarial/stress review (`--adversarial`, *"try to break this"*, *"tear this apart"*, *"对抗审查"*, *"实证审查"*) or for high-risk changes:

1. **Frame intent:** Restate the change's intended behavior concisely from the user request, commits, and spec/PR.
2. **Adversarial brief (isolated/read-only or separate worktree):** Instruct reviewer(s) to **break the change and prove every finding with a real run** — a failing test, minimal repro script, or command output showing actual vs. intended behavior. Leave out unrun speculation, style preferences, naming nitpicks, and hypothetical future risks. `"No verified findings"` is a valid result.
3. **Verify & filter:** Re-run each claimed repro command yourself. Keep **only** findings whose real output demonstrates a failure breaking the stated intent; merge findings sharing a root cause; drop everything unproven and briefly report how many unverified findings were dropped and why.

## 代码作者画像与仓库衰退预判 (Author Assessment)

Activate in any of these cases:

- the user explicitly asks for this review in any wording, for example *"这个人什么水平"*, *"分析作者水平"*, *"指出他的坏习惯"*, *"重构计划与实际提交的差距"*, *"半年后这个仓库会烂成什么样"*, "assess the author", "author level", "half a year from now"
- the user asks for a blunt or harsh review (`*"不要安慰"*`, *"说真话"*, "be brutally honest")

Unlike every other mode in this skill, the subject is the **authors** and the **trajectory of the repository**, not only the current diff. This is a diagnostic, not a closeout: it does not run the acceptance gate, and it does not produce a conformity statement.

### Hard rules

1. **No comfort, no flattery.** No "overall solid work", no praise sandwich, no softened verbs ("might want to consider"). State the verdict directly. If the work is good, the evidence says so; if it is not, say that.
2. **Every judgement carries `file:line`.** A claim without a location in the repository is dropped, not reworded. Commits count as locations: cite the short SHA.
3. **Separate fact from inference.** Facts are what the code and git history show. Inferences are what they suggest about the author. Keep the two apart; label an inference that the evidence only partly supports.
4. **No guessing about identities.** Assess the work, not the person. Do not infer age, education, employer, or intent beyond what the commits show. Pronouns follow the repository's history; use they/them when the author is not named.
5. **No personal insults.** Blunt about habits and decisions, never about the person.

### Step 1 — Read the whole repository

Do not stop at the diff. Read the full tree, the commit log, and the PR/issue record.

```bash
git log --reverse --stat --format='%h %ad %s' --date=short | head -n 400
git log --reverse --format='%h %ad %s' --date=short --numstat > /tmp/author-numstat.txt
git shortlog -sne
gh pr list --state all --limit 50 --json number,title,body,mergedAt,additions,deletions,files
gh issue list --state all --limit 50 --json number,title,body,state
```

Build a working profile before judging anything:

- **Scope:** what the repository is for, and how many distinct concerns it carries.
- **Size and rhythm:** total files and lines, commits per week, the longest gap, the largest single commit.
- **Structure:** where logic lives, what is duplicated, what is dead, what is generated or copied.
- **Test coverage:** which parts have tests, which do not, and whether the tests assert behavior or only existence.
- **Churn:** the files that keep changing. `git log --format= --name-only | sort | uniq -c | sort -rn | head -n 30`
- **Reverts and fixes:** `git log --oneline --grep='revert\|fix\|hotfix\|wip' -i`

### Step 2 — Judge the author's level objectively

Give one level with its evidence. Pick from, or describe in the same terms as:

| Level | What the commits show |
|-------|-----------------------|
| Beginner | Code does not run without help; concepts are copied without understanding; no tests |
| Junior | Runs, with guidance; fixes are local patches; tests are missing or trivial |
| Mid-level | Owns a feature end to end; tests exist; patterns are reused from examples |
| Senior | Owns a system; anticipates failure modes; tests encode behavior; changes stay small and reversible |
| Staff / principal | Shapes how the whole team works; removes whole classes of problems; leaves the repository easier than found |

Support the level with at least three independent pieces of evidence (for example: code structure, test quality, commit hygiene, documentation accuracy, decision record). Note the strongest and the weakest signal.

### Step 3 — Habits the author cannot see

Identify recurring habits that the author does not appear to notice, and that cost the repository. Each habit needs:

- **Name** — one short phrase.
- **Pattern** — what repeats across commits or files.
- **Evidence** — at least two `file:line` or `<sha>` citations. One occurrence is an incident, not a habit.
- **Cost** — what the habit makes harder, slower, or wrong.
- **Why it is invisible** — what makes the habit feel correct to the author (for example: a linter accepts it, tests pass, the tool output looks clean).

Look especially for: commits that bundle unrelated changes, tests that pass without asserting behavior, documentation that diverges from the code, abstractions with one caller, copied blocks that drifted apart, dead code kept "for later", and checklists that exist in prose but not in the helper script or CI.

### Step 4 — Compare stated refactoring plans with actual commits

Find what the author said they would refactor: README roadmaps, TODO/FIXME comments, issues, PR descriptions, changelogs, design notes.

```bash
rg -n 'TODO|FIXME|XXX|HACK|roadmap|Roadmap|计划|重构|refactor' --glob '!**/node_modules/**'
gh issue list --state open --limit 50 --json number,title,body,createdAt
```

For each planned item, build one row:

| Plan (source) | Stated when | What the commits actually did | Gap |
|---------------|-------------|-------------------------------|-----|
| ... | `<sha>` or date | `<sha>`s touching the target | done / partial / not started / quietly dropped |

Judge the gap, not the plan: a plan that was honestly revised is a decision; a plan that was silently abandoned is debt. Count done, partial, and dropped items, and state the ratio.

### Step 5 — Forecast: what this repository looks like in six months

Project the current trajectory forward; do not describe a worst case that the evidence does not support. Base each item on a trend visible in the log (for example: growth rate without tests, number of habits in Step 3, ratio from Step 4, duplication that already drifted).

For each forecast:

- **What breaks** — a concrete component or file path that will become the bottleneck.
- **Trigger** — the change or scale at which it happens (for example: "when a fifth skill copies the same helper", "when the next PR edits `skills/x/SKILL.md` lines 200-260").
- **Signal to watch** — a measurable indicator that the forecast is coming true.

End with one paragraph: the single biggest risk, and the one change that removes it.

### Report format

```markdown
## Author Assessment

### Verdict
<one paragraph: the level, the strongest and weakest signal>

### Repository profile
- scope, size, commit rhythm, test coverage, churn hotspots (with numbers and paths)

### Invisible habits
1. **<habit name>** — pattern; evidence (`file:line`, `file:line`, `<sha>`); cost; why it is invisible
...

### Plan vs. commits
| Plan (source) | Stated when | Actual commits | Gap |
...

Ratio: N done / N partial / N dropped.

### Six months from now
1. **<what breaks>** at `path` — trigger; signal to watch
...

**Single biggest risk:** ...
**The one change that removes it:** ...

### Facts vs. inferences
- Fact: ...
- Inference: ...
```

### Final Report additions

When Author Assessment ran, include it as a section of the final report, after the acceptance summary. Do not let it replace the acceptance gate: failing to explain the author does not fail the gate, and passing the gate does not improve the assessment.

## Final Report (验收总结 / Acceptance Summary)

Model the final report on the DO-178C software accomplishment summary. Include:

- review target (uncommitted / branch / PR base)
- acceptance criteria and their status
- **traceability matrix** (requirement ↔ code ↔ verification)
- tests / proofs run, with output
- **problem report log**: every finding and its disposition (corrected / deferred / rejected) with the reason
- **residual risk register**: risks consciously accepted, with the reason
- if Two-Axis or Adversarial mode ran, separate `Standards` vs `Spec` results and dropped unproven claims
- if Author Assessment ran, the author verdict, invisible habits, plan-vs-commits ratio, and six-month forecast with `file:line` evidence
- the clean review result, or why a remaining finding was consciously rejected
- the conformity statement: "this change passes the acceptance gate", or the exact criterion that blocks it

Do not run another review solely to improve the final report wording. If the review exited clean and the gate criteria are met, report that as clean.