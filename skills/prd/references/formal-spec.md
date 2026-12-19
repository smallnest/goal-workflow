# Formal Requirements Specification (Opt-In: `--strict`)

Load this reference only when `--strict` is requested, for safety-critical/financial paths, or when the user asks for EARS / Design-by-Contract requirements.

## 1. EARS (Easy Approach to Requirements Syntax)

Every functional requirement (`FR-001`, `FR-002`, ...) must use one fixed sentence pattern instead of freeform prose:

| Type | Chinese template | English canonical form (STE) |
|---|---|---|
| **Ubiquitous** (普遍型) | 系统【应当】…… | `The system shall [response].` |
| **Event-driven** (事件型) | 当【触发事件】时，系统【应当】…… | `WHEN [trigger], the system shall [response].` |
| **State-driven** (状态型) | 在【某状态】下，系统【应当】…… | `WHILE [state], the system shall [response].` |
| **Unwanted behavior** (不满足型) | 如果【异常条件】，系统【应当】…… | `IF [undesirable condition], the system shall [response].` |
| **Complex** (复杂型) | 当【事件】且【状态】时，系统【应当】…… | Combine above clauses with `AND` / `OR` (optional `WHERE [precondition]`). |

## 2. Design by Contract (DbC) Triple

Attach exactly three checkable clauses to each `FR-N`:

- **Preconditions (前置条件):** observable inputs, auth, and state that must hold before the operation. State explicitly whether unmet preconditions are rejected or undefined.
- **Postconditions (后置条件):** observable outputs, state mutations, and side effects guaranteed on completion.
- **Invariants (不变式):** constraints that remain true across all states and operations.

Reject vague clauses like "valid input" or "handled properly" — if you cannot write an assertion for a clause, rewrite it.

```markdown
### FR-001: Reject duplicate priority update on archived task
- **Pattern:** Unwanted behavior (不满足型)
- **Statement:** IF the target task status is `archived`, the system shall reject priority updates with `409 Conflict`.
- **Preconditions:** Caller holds edit permission on `task_id`; `task.status == 'archived'`.
- **Postconditions:** HTTP `409` returned; `task.priority` and `updated_at` remain unchanged.
- **Invariants:** Archived tasks never mutate `priority`.
```
