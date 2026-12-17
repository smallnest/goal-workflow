# Trajectory & Say-Do Audit (`--audit`)

Load this reference when `/smell --audit` (or trajectory, say-do gap, or decay-risk audit) is requested.

## Guardrails: Candor Without Theatrics

1. **Critique code and trajectory, not people:** never speculate about author skill or intent; inspect observable patterns across commits and files.
2. **No comfort-padding, no performative harshness:** avoid both soothing qualifiers (*"overall clean"*) and adversarial sycophancy (exaggerating intentional MVP trade-offs into doom scenarios).
3. **Hard evidence gate:** drop every claim that lacks both exact `file:line` references and git evidence (`commit SHA`s or measured churn counts). Mark any deliberate trade-off acknowledged in `docs/adr/` or `README.md` as intentional before criticizing it.

## 1. Recurring Degradation Habits (Git History Mining)

Inspect recent commits (`git log --stat -n 50`, churn rankings by file, `fix:`/`revert` streaks, and co-change clusters) to surface engineering habits that repeat across **at least 2 commits**:

- **Branch stacking:** new features keep appending branches to the same conditional, switch, or handler instead of introducing a registry, table, or seam.
- **Symptom patching:** repeated bugfix commits add null checks, retries, or special-case guards without addressing the upstream invalid state.
- **Non-convergent churn:** the same files change repeatedly across unrelated features (Shotgun Surgery / Divergent Change in motion) without structural stabilization.
- **Test-seam erosion:** production behavior evolves while seam tests are bypassed, skipped, or replaced with implementation-coupled mocks.

Each finding must cite **2+ `commit SHA`s**, affected **`file:line`s**, and the concrete recurring pattern.

## 2. Say-Do Gap (Stated Plans vs. Actual Code)

Compare stated architectural intent (`README.md`, `docs/adr/`, `CLAUDE.md`/`AGENTS.md`, `TODO`/`FIXME` notes, and `refactor:`/`migrate:`/`cleanup:` commit messages) against the actual codebase and commit diffs:

- **Half-finished refactors:** promised migrations that stalled mid-way, leaving the old and new paths coexisting indefinitely.
- **Unenforced ADRs / rules:** documented boundaries or invariants violated in newer commits (`file:line` + introducing `commit SHA`).
- **Cosmetic refactors:** commits titled `refactor` or `cleanup` whose diff only renamed symbols or added pass-through wrappers while leaving coupling intact.

Each finding must pair the **quoted claim + source** against the **observed `file:line` + `commit SHA`**.

## 3. Compounding Decay Forecast (Churn × Structural Coupling)

Multiply **measured git churn** by **verified structural defects** (high fan-in coupling, duplicated knowledge, missing seam tests, dual-track state) to project the **top 2–3 concrete failure points** likely to stall delivery or trigger regressions over the next ~6 months on the current trajectory.

For each risk point, report:
- **Multiplier:** churn count/frequency × structural defect (`file:line` + `commit SHA`s).
- **Concrete failure mode:** exactly how future changes break or slow down (no generic *"unmaintainable"* prose).
- **Smallest structural lever:** targeted fix routed to `/refactor` (code/boundary) or `/retro-it` (CI/type/lint guardrail).

## Report Addendum

When `--audit` runs, append these three sections to `tasks/smell-report-<YYYY-MM-DD-HHmm>.md`:
- `## Trajectory & Recurring Habits`
- `## Say-Do Gap (Promises vs. Code)`
- `## 6-Month Compounding Risk Forecast (Churn × Coupling)`
