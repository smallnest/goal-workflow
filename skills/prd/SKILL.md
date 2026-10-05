---
name: prd
description: "Generate a Product Requirements Document (PRD) for a new feature using EARS requirements syntax and design-by-contract (preconditions, postconditions, invariants). Use when planning a feature, starting a new project, or when asked to create a PRD. After PRD is confirmed, use /prd-to-spec (optional) for technical design, then /to-issues to create implementable tickets. Triggers on: create a prd, write prd for, plan this feature, requirements for, spec out, EARS, design by contract, 写PRD, 需求文档, 需求分析, 规格说明, 契约式设计, 形式化需求."
user-invocable: true
---

# PRD Generator

Create detailed Product Requirements Documents that are clear, actionable, and suitable for implementation. After PRD is confirmed, use `/to-issues` to decompose it into Issues, and optionally `/prd-to-spec` for technical design before that.

---

## The Job

1. Receive a feature description from the user
2. Ask clarifying questions to cover key ambiguities — scale the count to complexity, not a fixed number (see Step 1)
3. Generate a structured PRD based on answers
4. **Present PRD to user for review** — ask "Please review the PRD. Let me know if any adjustments are needed, or reply OK to confirm."
5. Apply any adjustments, then save to `tasks/prd-[feature-name].md`
6. **Suggest next steps** (see Step 3)

**Important:** Do NOT start implementing. Just create the PRD.

---

## Step 1: Clarifying Questions

Ask only critical questions where the initial prompt is ambiguous. **Scale the number of questions to the feature's complexity — the goal is covering key ambiguities, not hitting a fixed count:**

- **Simple, well-scoped feature:** 2-3 questions
- **Typical feature:** 3-5 questions
- **Complex feature** (multiple user roles, cross-system integration, significant ambiguity): 6-8 questions

If a dimension is already unambiguous from the user's input, skip it — don't ask filler questions just to reach a number. Focus on:

- **Problem/Goal:** What problem does this solve?
- **Core Functionality:** What are the key actions?
- **Scope/Boundaries:** What should it NOT do?
- **Success Criteria:** How do we know it's done?

### Format Questions Like This:

```
1. What is the primary goal of this feature?
   A. Improve user onboarding experience
   B. Increase user retention
   C. Reduce support burden
   D. Other: [please specify]

2. Who is the target user?
   A. New users only
   B. Existing users only
   C. All users
   D. Admin users only

3. What is the scope?
   A. Minimal viable version
   B. Full-featured implementation
   C. Just the backend/API
   D. Just the UI
```

This lets users respond with "1A, 2C, 3B" for quick iteration. Remember to indent the options.

---

## 需求设计阶段：形式化规约 (Requirements Design: Formal Specification)

Borrowed from aerospace and automotive requirements engineering (借鉴航空与汽车行业的"形式化规约"). In DO-178C and ISO 26262 environments, prose requirements are not allowed into development, because natural language is ambiguous. Apply two disciplines to every requirement in this PRD:

1. **EARS 句式 (Easy Approach to Requirements Syntax)** — every requirement must be written in one fixed sentence pattern, never in prose.
2. **契约式设计 (Design by Contract, DbC)** — every requirement must define its precondition (Inputs), postcondition (Outputs), and invariant.

### EARS 五种句式

| # | 句式类型 | 模板 | 适用场景 |
|---|---------|------|----------|
| 1 | 普遍型 (Ubiquitous) | 系统【应当】…… | 无触发条件、任何时刻都必须成立的功能 |
| 2 | 事件型 (Event-driven) | 当【触发事件】时，系统【应当】…… | 由用户操作或外部信号触发的行为 |
| 3 | 状态型 (State-driven) | 在【某状态】下，系统【应当】…… | 仅当系统处于特定状态时才成立 |
| 4 | 不满足型 (Unwanted behavior) | 如果【某条件不成立 / 异常发生】，系统【应当】…… | 失败路径、异常输入、防御性行为 |
| 5 | 复杂型 (Complex) | 当【事件】且【状态】时，系统【应当】…… | 用 AND / OR 组合上述句式 |

English canonical forms (STE):

- Ubiquitous: "The system shall [response]."
- Event-driven: "WHEN [trigger], the system shall [response]."
- State-driven: "WHILE [state], the system shall [response]."
- Unwanted behavior: "IF [undesirable condition], the system shall [response]."
- Complex: combine the above with AND / OR.

### 契约式设计 (Design by Contract, DbC)

Borrowed from DO-178C module contracts. Each functional requirement is a contract. Define exactly three clauses:

| 契约 | 定义 | 反例（不合格写法） |
|------|------|--------------------|
| **前置条件 (Preconditions / Inputs)** | 操作开始前必须成立的条件：输入、状态、权限、依赖 | "用户输入合法时"（未定义何谓合法） |
| **后置条件 (Postconditions / Outputs)** | 操作结束后必然成立的结果：输出值、状态变更、副作用 | "正确处理请求"（无具体结果） |
| **不变式 (Invariants)** | 在整个生命周期内始终成立的约束，跨多个操作成立 | "数据是好的"（无法验证） |

Rules:

- Write the contract, not the implementation. No code, no UI detail, no algorithm.
- A precondition that is not met means the behavior is out of contract. The requirement must state whether the system rejects it explicitly or leaves it unspecified.
- A postcondition must be checkable after the operation, and an invariant must be checkable at any time. If you cannot write a check, the clause is vague and must be rewritten.
- Every FR below must follow an EARS pattern and carry the DbC triple. See [Functional Requirements](#4-functional-requirements).

**Effect:** structured requirements remove most of the ambiguity that makes AI agents misread or hallucinate business logic. The more structured the input, the smaller the hallucination space.

---

## Edge Cases & Fallback

| Scenario | Handling |
|----------|----------|
| User skips clarifying questions (e.g., replies "whatever", "just write it") | Fill with reasonable defaults, mark with `[Assumption]` in PRD, prompt user to confirm during review |
| User input is too vague (e.g., "add a feature") | Ask once for specifics; if still vague, infer from project context and mark assumptions |
| `tasks/` directory does not exist | Auto-create `tasks/` directory |
| feature-name is hard to extract from input | Ask the user directly: "Suggested PRD filename is prd-XXX.md, please confirm or modify" |
| User requests PRD changes after review | Apply changes and re-save without re-running the clarification flow |
| PRD content exceeds 500 lines | Suggest the user consider splitting into multiple sub-feature PRDs |
| User declines to proceed | Just save the PRD, user can run `/to-issues` later |
| Issue creation needed later | Suggest running `/to-issues` with the saved PRD file |

---

## Step 2: PRD Structure

Generate the PRD with these sections:

### 1. Introduction/Overview
Brief description of the feature and the problem it solves. Use plain language — avoid jargon or explain it. Assume the reader may be a junior developer or AI agent.

### 2. Goals
Specific, measurable objectives (bullet list).

### 3. User Stories
Each story needs:
- **Title:** Short descriptive name
- **Description:** "As a [user], I want [feature] so that [benefit]"
- **Acceptance Criteria:** Verifiable checklist of what "done" means

**Numbering rule:** US-001, US-002, US-003... (three digits, starting from 001). Each US should be independently implementable and small enough to complete within one focused agent session.

**Mandatory E2E test story:** Every PRD MUST include one end-to-end (E2E) test user story as the **last** user story. It validates the complete feature flow across the whole stack — from user action through UI, API, and data layer — not an isolated unit. Its acceptance criteria describe the full happy-path journey a real user takes to accomplish the feature's core goal, plus at least one critical edge/failure path, all asserted through an automated E2E test (e.g., Playwright/Cypress for UI, or an API-level integration test for backend-only features). This story depends on all others and confirms the feature works as a whole.

**Acceptance criteria self-check template:** Each criterion must satisfy at least one of the following, otherwise it is considered "vague" and must be rewritten:
- Observable: describes a specific UI state or API response (e.g., "button shows confirmation dialog")
- Testable: has clear input/output pairs (e.g., "entering an empty email shows a red warning")
- Verifiable: can be checked by tools (e.g., "Typecheck/lint passes")
- ❌ Bad example: "works correctly", "good user experience", "excellent performance" → these are unverifiable

**Format:**
```markdown
### US-001: [Title]
**Description:** As a [user], I want [feature] so that [benefit].

**Acceptance Criteria:**
- [ ] Specific verifiable criterion
- [ ] Another criterion
- [ ] Typecheck/lint passes
- [ ] **[UI stories only]** Verify in a browser (e.g., via the `run` skill)
```

**E2E story format:**
```markdown
### US-NNN: End-to-end test of [feature] flow
**Description:** As a QA engineer, I want an automated end-to-end test covering the full [feature] journey so that we catch regressions across the entire stack.

**Acceptance Criteria:**
- [ ] Automated E2E test simulates the full happy path (user action → UI → API → data → visible result)
- [ ] Covers at least one critical edge/failure path (e.g., invalid input, empty state, permission denied)
- [ ] Test runs in CI and passes
- [ ] Test is independent and repeatable (sets up and tears down its own data)
```

**Important:** 
- Acceptance criteria must be verifiable, not vague. "Works correctly" is bad. "Button shows confirmation dialog before deleting" is good.
- **For any story with UI changes:** Always include "Verify in a browser" as acceptance criteria (e.g., via the `run` skill). This ensures visual verification of frontend work.

### 4. Functional Requirements

Functional requirements are the core deliverable. Each FR is a **contract**: one EARS sentence pattern plus a DbC triple.

**FR specification:**

- Each FR starts with `FR-N:` (N increments from 1).
- The requirement statement MUST follow one of the five [EARS patterns](#ears-五种句式). Prose requirements are not allowed.
- Each FR MUST carry the DbC triple — **前置条件 / 后置条件 / 不变式** (see [契约式设计](#契约式设计-design-by-contract-dbc)).
- Describe **one** specific behavior. Avoid combining multiple "and"-linked behaviors in a single FR.
- If the sentence itself needs an explicit precondition, use the EARS optional clause: `WHERE [condition]`.

**Format:**
```markdown
### FR-1: [一句话行为]

- **句式类型:** [普遍型 / 事件型 / 状态型 / 不满足型 / 复杂型]
- **需求陈述 (EARS):** [符合所选句式的单句陈述，中英文均可]
- **前置条件 (Preconditions):**
  - [操作开始前必须成立的条件]
- **后置条件 (Postconditions):**
  - [操作结束后必然成立的结果]
- **不变式 (Invariants):**
  - [始终成立的约束]
```

### 5. Non-Goals (Out of Scope)
What this feature will NOT include. Critical for managing scope.

### 6. Design Considerations (Optional)
- UI/UX requirements
- Link to mockups if available
- Relevant existing components to reuse

### 7. Technical Considerations (Optional)
- Known constraints or dependencies
- Integration points with existing systems
- Performance requirements

### 8. Success Metrics
How will success be measured?
- "Reduce time to complete X by 50%"
- "Increase conversion rate by 10%"

### 9. Open Questions
Remaining questions or areas needing clarification.

---

## Output

- **Format:** Markdown (`.md`)
- **Location:** `tasks/`
- **Filename:** `prd-[feature-name].md` (kebab-case)

---

## Step 3: Next Steps

After the PRD is saved, suggest the user:

```
✅ PRD saved to tasks/prd-[feature-name].md

Next steps:
  /prd-to-spec  →  Generate technical SPEC (optional — for complex features)
  /to-issues    →  Decompose into Issues and create tickets

Or go straight to implementation:
  /to-issues    →  Create Issues, then /goal to implement
```

If the user wants to proceed, invoke the corresponding skill.

---

## Example PRD

```markdown
# PRD: Task Priority System

## Introduction

Add priority levels to tasks so users can focus on what matters most. Tasks can be marked as high, medium, or low priority, with visual indicators and filtering to help users manage their workload effectively.

## Goals

- Allow assigning priority (high/medium/low) to any task
- Provide clear visual differentiation between priority levels
- Enable filtering and sorting by priority
- Default new tasks to medium priority

## User Stories

### US-001: Add priority field to database
**Description:** As a developer, I need to store task priority so it persists across sessions.

**Acceptance Criteria:**
- [ ] Add priority column to tasks table: 'high' | 'medium' | 'low' (default 'medium')
- [ ] Generate and run migration successfully
- [ ] Typecheck passes

### US-002: Display priority indicator on task cards
**Description:** As a user, I want to see task priority at a glance so I know what needs attention first.

**Acceptance Criteria:**
- [ ] Each task card shows colored priority badge (red=high, yellow=medium, gray=low)
- [ ] Priority visible without hovering or clicking
- [ ] Typecheck passes
- [ ] Verify in a browser (e.g., via the `run` skill)

### US-003: Add priority selector to task edit
**Description:** As a user, I want to change a task's priority when editing it.

**Acceptance Criteria:**
- [ ] Priority dropdown in task edit modal
- [ ] Shows current priority as selected
- [ ] Saves immediately on selection change
- [ ] Typecheck passes
- [ ] Verify in a browser (e.g., via the `run` skill)

### US-004: Filter tasks by priority
**Description:** As a user, I want to filter the task list to see only high-priority items when I'm focused.

**Acceptance Criteria:**
- [ ] Filter dropdown with options: All | High | Medium | Low
- [ ] Filter persists in URL params
- [ ] Empty state message when no tasks match filter
- [ ] Typecheck passes
- [ ] Verify in a browser (e.g., via the `run` skill)

### US-005: End-to-end test of task priority flow
**Description:** As a QA engineer, I want an automated end-to-end test covering the full priority journey so that we catch regressions across the entire stack.

**Acceptance Criteria:**
- [ ] E2E test creates a task, sets its priority via the edit modal, and asserts the badge color updates on the card
- [ ] Test applies a priority filter and asserts only matching tasks remain visible
- [ ] Covers edge case: filtering to a priority with no tasks shows the empty state message
- [ ] Test runs in CI and passes
- [ ] Test sets up and tears down its own task data

## Functional Requirements

### FR-1: 新任务默认优先级
- **句式类型:** 普遍型 (Ubiquitous)
- **需求陈述:** 系统应当为新创建的任务赋予默认优先级 medium。
- **前置条件:** 创建任务的请求已通过鉴权
- **后置条件:** 新任务存在，且 priority = 'medium'
- **不变式:** priority 取值只能为 'high' | 'medium' | 'low'

### FR-2: 显示优先级徽标
- **句式类型:** 普遍型 (Ubiquitous)
- **需求陈述:** 系统应当在每个任务卡片上显示对应优先级的彩色徽标。
- **前置条件:** 任务数据已加载
- **后置条件:** 卡片显示徽标，颜色映射 high=红 / medium=黄 / low=灰
- **不变式:** 徽标颜色与任务 priority 始终一致

### FR-3: 修改任务优先级
- **句式类型:** 事件型 (Event-driven)
- **需求陈述:** 当用户在编辑弹窗中选择了新的优先级时，系统应当立即保存该修改。
- **前置条件:** 任务存在；用户拥有该任务的编辑权限；新值 ∈ {high, medium, low}
- **后置条件:** 任务 priority 更新为新值；徽标颜色随之更新
- **不变式:** 任务始终有且仅有一个合法 priority

### FR-4: 按优先级过滤任务列表
- **句式类型:** 状态型 (State-driven)
- **需求陈述:** 在列表处于"已选择过滤条件"的状态下，系统应当只显示与所选优先级匹配的任务。
- **前置条件:** 过滤值 ∈ {All, High, Medium, Low}
- **后置条件:** 列表仅显示匹配任务；过滤值写入 URL 参数
- **不变式:** 过滤不改变任务集合本身

### FR-5: 无匹配任务时的空状态
- **句式类型:** 不满足型 (Unwanted behavior)
- **需求陈述:** 如果当前过滤条件下没有匹配的任务，系统应当显示空状态提示。
- **前置条件:** 过滤条件已生效
- **后置条件:** 列表区域显示空状态消息，不显示任何任务卡片
- **不变式:** 空状态与列表内容互斥

### FR-6: 列内按优先级排序
- **句式类型:** 复杂型 (Complex)
- **需求陈述:** 当任务按状态列分组时，系统应当先按状态分组，再在每组内按优先级降序排序（high > medium > low）。
- **前置条件:** 至少存在一个状态列
- **后置条件:** 每个状态列内的任务按优先级降序排列
- **不变式:** 排序不增删任务，仅改变顺序

## Non-Goals

- No priority-based notifications or reminders
- No automatic priority assignment based on due date
- No priority inheritance for subtasks

## Technical Considerations

- Reuse existing badge component with color variants
- Filter state managed via URL search params
- Priority stored in database, not computed

## Success Metrics

- Users can change priority in under 2 clicks
- High-priority tasks immediately visible at top of lists
- No regression in task list performance

## Open Questions

- Should priority affect task ordering within a column?
- Should we add keyboard shortcuts for priority changes?
```

---

## Checklist

Before saving the PRD:

- [ ] Asked clarifying questions with lettered options
- [ ] Incorporated user's answers
- [ ] User stories are small and specific
- [ ] Included a mandatory end-to-end (E2E) test story as the last user story
- [ ] Functional requirements follow EARS sentence patterns (普遍型 / 事件型 / 状态型 / 不满足型 / 复杂型), not prose
- [ ] Each FR carries a DbC contract: preconditions, postconditions, invariants
- [ ] Non-goals section defines clear boundaries
- [ ] Saved to `tasks/prd-[feature-name].md`
- [ ] Suggested next steps: `/prd-to-spec` (optional) and `/to-issues`
