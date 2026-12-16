# Strict Formal Acceptance Gate (`--strict`)

Load this reference when `--strict` is passed or when reviewing high-risk / safety-critical changes requiring full auditability.

## 1. Bidirectional Traceability Matrix

Map every item across `Requirement ↔ Code ↔ Verification`:
- **Forward trace:** every requirement in scope maps to code in the diff (`unimplemented requirement` if missing) and to a real test or proof (`unverified requirement` if missing).
- **Backward trace:** every changed file/function traces back to a requirement or explicit rationale (`orphan change` if none) and has test/proof coverage (`untested behavior` if missing).

| Requirement | Code | Verification | Status |
|---|---|---|---|
| `REQ-1: ...` | `pkg/foo.go:12-40` | `TestFoo` | ✅ |

## 2. Formal Verification Evidence

Every finding or clean claim requires one of:
1. **Executable proof (preferred):** minimal failing test or repro script actually executed.
2. **Precise argument:** step-by-step inputs, states, and control flow when repro is impractical (e.g. concurrency).
3. **Deterministic tool verdict:** real output from `go vet`, `tsc --noEmit`, `golangci-lint`, `semgrep`, etc.

Reject speculative risks without concrete inputs and clean verdicts without verification output.

## 3. Acceptance Checklist & Summary

- [ ] Every requirement implemented and verified with real output
- [ ] Zero unapproved orphan changes
- [ ] **Problem report log:** every finding dispositioned (`corrected` / `deferred` / `rejected` with reason)
- [ ] **Residual risk register:** any accepted risks documented with rationale
- [ ] Explicit conformity verdict: `"Passes acceptance gate"` or exact blocking criterion
