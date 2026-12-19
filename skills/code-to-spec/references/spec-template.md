# Reverse-Engineered SPEC Template & Heuristics

## Document Skeleton

```markdown
# SPEC: <Project Name>

> Reverse-engineered specification — generated <YYYY-MM-DD> from commit `<head-sha>`; baseline `<base-sha>`; worktree `<clean|dirty>`

## 1. Overview
- **Purpose:** one paragraph on what problem the system solves and for whom.
- **Key Capabilities:** user-visible capabilities.
- **Architecture Style:** e.g. modular monolith, CLI tool, event-driven service.

## 2. Tech Stack & Project Structure
| Layer | Technology | Version |
|---|---|---|
| Language / Framework / Store / Build / Test / Deploy | ... | ... |

Directory tree annotating top-level module responsibilities.

## 3. Data Model
- Core entities, fields, relationships, constraints, and valid state transitions.

## 4. API Surface
- Endpoints / CLI commands / RPCs / public library functions + request/response/error schemas and auth.

## 5. Configuration & External Dependencies
| Variable / Key | Required | Default | Purpose |
|---|---|---|---|

| External Service | Purpose | Failure Impact |
|---|---|---|

## 6. Business Rules & Non-Functional Characteristics
- Observed invariants, validation rules, error taxonomy, retry/auth/security/performance patterns.

## 7. Testing Strategy, Known Gaps & Assumptions
- Test types, coverage blind spots, `[Unknown]` claims, `[Inferred]` assumptions, code-vs-doc discrepancies, and `Possible defect` findings.
```

## Extraction Heuristics

- **Evidence labels:** mark every rule, contract, or behavior as `[Observed]`, `[Inferred]`, or `[Unknown]`. `[Observed]` describes current code; it does not prove intent.
- **Purpose:** check entry points and test descriptions before READMEs.
- **Business rules:** look at boundary validators, guard clauses, error strings, and behavioral test assertions.
- **Contracts:** scan router registrations, OpenAPI/proto files, Zod/Pydantic/struct validation tags, CLI flags, ORM models, and migrations in chronological order.
- **Possible defects:** when behavior disagrees with tests, docs, invariants, or adjacent paths, record the contradiction under Known Gaps instead of writing the bug into the specification as desired behavior.
