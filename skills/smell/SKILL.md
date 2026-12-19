---
name: smell
description: "Detect architectural anti-patterns, shallow modules, coupling/cohesion smells, complexity hotspots, observability gaps, and optional MISRA-inspired safety violations, validated against real callers and workload. Supports optional `--audit` mode for git trajectory habits, say-do gap, and compounding churn x coupling risk. Triggers on: /smell, code smell, architecture smell, find anti-patterns, --audit, repo audit, 架构坏味道, 代码坏味道, 复杂度分析, 演化审计, 演进风险."
user-invocable: true
---

# smell — Context-Validated Architecture & Code Smell Detector

Audit a codebase or diff for structural problems, shallow modules, algorithmic hotspots, and observability gaps without false-positive threshold noise.

## Step 1: Scope & Domain Grounding

1. Clarify scope (default **Hotspot-first** via `git log --name-only -n 50` for active/large repos, or **Full project** for <100 files; also supports specific module or `git diff`).
2. Read `docs/agents/workflow.md`, `GLOSSARY.md`, and `docs/adr/` if present so findings use real domain terms and don't re-litigate settled ADRs unless real friction justifies it.

## Step 2: Gather Candidate Signals in Parallel

Spawn read-only exploration subagent(s) across:
- **Structure & Coupling:** directory layering, circular imports, God Objects, Shotgun Surgery, Divergent Change.
- **Module Depth & Seams (Ousterhout lens):** shallow pass-through wrappers, fragmented locality, single-adapter speculative seams. Apply the **Deletion Test**: *"If I inlined this wrapper, would complexity spread awkwardly or would accidental indirection simply vanish?"*
- **Complexity & Observability:** nested loops, N+1 queries, repeated linear scans, sort-in-loop; missing critical-path/third-party logging with key IDs/params (and no raw secrets).
- **Test & Naming Health:** missing seam coverage, implementation-coupled mocks, vague names.

Detailed smell definitions: [references/smell-catalog.md](./references/smell-catalog.md).
Observability rules & opt-in MISRA safety rules (hard prohibitions on safety-critical paths): [references/safety-and-observability.md](./references/safety-and-observability.md).

## Step 3: Validate Context & Deduplicate (Mandatory)

**Heuristics are candidates, not findings.** Read callers, workload, history, and existing framework/access-log mitigations before confirming:
1. Merge symptoms sharing one root cause into **one finding** with one **Primary principle** (`SRP`/`OCP`/`DIP`/`DRY`/`KISS`/`YAGNI`/`Composition`/`Separation of Concerns`/`Fail Fast`/`Measure First`/`Observability`) — never split one issue across overlapping labels.
2. Static Big-O hotspots without workload/profiler proof belong under **Candidates Requiring Measurement**, excluded from severity totals.
3. Severity rubric:
   - `Critical`: correctness, reliability, security, data consistency, or measured system impact.
   - `Warning`: repeated change cost or clear runtime/maintenance friction.
   - `Suggestion`: local low-impact improvement with evidence.
4. Prioritize by expected benefit: combine user/business impact, likely frequency, evidence confidence, and remediation cost. Drop findings with no concrete change or operating benefit; do not recommend mechanical cleanup merely because a catalog label matches. Each confirmed finding must state **why now** and the smallest verifiable improvement.

## Optional `--audit` Mode (Trajectory, Say-Do Gap & Compounding Risk)

When `--audit` (or trajectory/say-do/decay audit) is requested, load [references/audit-trajectory.md](./references/audit-trajectory.md) and evaluate three history-backed dimensions — critiquing code and trajectory rather than people, with zero performative harshness or unproven claims:
1. **Recurring degradation habits:** repeated anti-patterns across 2+ commits (`git log --stat -n 50`, churn, fix/revert streaks).
2. **Say-Do gap:** mismatches between stated plans (`README.md`, `docs/adr/`, `refactor:` commits, `TODO`s) and actual code/diffs.
3. **Compounding decay forecast:** top 2–3 failure points over ~6 months from **measured churn × structural coupling**, citing exact `file:line` + `commit SHA`s.

## Step 4: Save Report

Save to `tasks/smell-report-<YYYY-MM-DD-HHmm>.md` covering: Executive Summary, Architectural Style vs. Reality, Findings by Severity/Priority (with `file:line`, Impact/Frequency, Evidence strength `Measured|Observed|Inferred`, Confidence, Smallest Recommendation, Why Now, Verification), Candidates Requiring Measurement, Deepening Opportunities, and an effort-aware Prioritized Roadmap. When `--audit` runs, append the 3 trajectory sections and route structural fixes to `/refactor` and recurring habit guardrails to `/retro-it`. Present a concise summary to the user.
