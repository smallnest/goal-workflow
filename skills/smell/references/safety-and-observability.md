# Observability & Safety Rules

## 1. Observability Rules

Verify whether existing access logs, SQL logs, or tracing spans already record the facts before flagging. Never demand logging inside tight loops or pure getters.

- **Critical-Path Logging:** log entry, decisive branches (state transition, retry, rollback), persistence, and outcome on money/state/job flows.
- **Outbound / Third-Party Boundaries:** log before and after external HTTP/RPC, DB, MQ, cache, storage, or payment/SMS calls.
- **Key Parameters Required:** every log must carry correlation/request ID, business key (order/user/task ID), outcome-determining inputs, status/response code, and error detail — never bare `"call failed"` prose.
- **Silent Catch:** never swallow exceptions or return silent defaults without logging context.
- **Secrets / PII Boundary:** mask tokens, passwords, full card numbers, and raw PII; log IDs instead of raw payloads.

## 2. MISRA-Inspired Safety Rules (Hard Prohibitions)

Apply as **confirmed findings** (no candidate stage) on safety-critical or deterministic paths (embedded, automotive, aerospace, medical, payments, real-time, core infra). Outside those domains, report only as **advisory suggestions**. Prefer static analyzer output (`clang-tidy`, `cppcheck`, `semgrep`, `CodeQL`, `go vet`, `tsc --noEmit`) as evidence.

| ID | Rule | Prohibits |
|---|---|---|
| **S1** | Bounded recursion | Unbounded recursive calls |
| **S2** | No hot-path heap alloc | `malloc`/`new`/alloc in real-time/per-request critical paths |
| **S3** | Pointer depth limit | >2 levels of pointer/reference indirection or raw pointer arithmetic |
| **S4** | Structured control flow | `goto`, `setjmp`/`longjmp`, `exit()` in libraries |
| **S5** | Loop nesting limit | >3 nested loop constructs per function |
| **S6** | Bounded loops | Loops without a guaranteed bound or exit condition |
| **S7** | No UB reliance | Signed overflow, uninitialized reads, eval-order dependence |
| **S8** | Explicit conversions | Implicit narrowing/widening or mixed signed/unsigned comparisons |
| **S9** | No unsafe aliasing | Union type punning or unchecked `reinterpret_cast` |
| **S10** | Checked errors | Ignored return/error codes or swallowed errors on critical paths |
| **S11** | Bounded exits | Excessive exit points obscuring control flow |
| **S12** | Type-safe variadics | Unsafe C-style varargs |
| **S13** | No hidden global mutable state | Non-reentrant shared mutable state on critical paths |
