# goal-workflow 项目 Review

> 审查对象：`goal-workflow` 当前仓库  
> 审查重点：主工作流、执行编排、评审和交付环节，以及相关模板与验证脚本  
> 验证方式：静态审查、现有 `scripts/validate.py`、临时 Git 仓库行为复现

## 一、对项目的理解

这个项目的定位很有价值。它试图把 AI Coding 从单次代码生成，扩展成一套可重复执行、可验证、可恢复的软件工程工作流。

我认为它最有潜力的方向，是成为 **面向 Coding Agent 的软件工程工作流标准库**。

目前的 17 个 Skills 已经覆盖了较完整的软件开发生命周期。

| 阶段 | Skills | 职责 |
|---|---|---|
| 初始化 | `goal-workflow-setup` | 建立仓库级工作流契约 |
| 项目理解 | `understand`、`code-to-spec` | 理解存量系统、逆向提取规格 |
| 需求分析 | `prd`、`spec` | 需求深挖、规格设计 |
| 任务拆分 | `to-issues` | 垂直切片、依赖关系 |
| 开发执行 | `implement-it`、`loop-it`、`graph` | 单任务、串行、并行开发 |
| 质量保障 | `review-it`、`verify-it` | 独立评审、行为验证 |
| 代码治理 | `smell`、`refactor`、`debug-it` | 坏味道识别、重构、排障 |
| 交付 | `walkthrough`、`ship-it` | 交付证据、合并与关闭 |
| 持续改进 | `retro-it` | 复盘与经验沉淀 |

整体设计已经形成三个层次。

```text
                 需求与知识层
       understand / prd / spec / code-to-spec
                        │
                        ▼
                   任务编排层
          to-issues / loop-it / graph
                        │
                        ▼
                   工程执行层
       implement-it / review-it / ship-it
                        │
                        ▼
                  验证与反馈
       verify-it / walkthrough / retro-it

       横向能力：debug-it / smell / refactor
       基础设施：goal-workflow-setup
```

**我的总体评价是，单个 Skill 的设计理念比较成熟，多个 Skill 组合执行时的契约和状态管理还有明显提升空间。**

本次重点审查了主工作流、执行编排、评审和交付环节，检查了相关模板及验证脚本，并使用临时 Git 仓库复现了两个问题。辅助 Skills 尚未全部进行独立的端到端测试。

## 二、值得保留的设计

### 1. 垂直切片贯穿整个工作流

从 `to-issues` 到 `implement-it`，强调：

- 独立可演示的行为。
- 可证伪的验收条件。
- 一次实现一个验收条件。
- 从公开接口验证行为。
- 避免测试依赖内部实现。

这套理念非常适合 Coding Agent，能够有效约束过度设计和一次性生成大量未经验证的代码。

建议作为项目的核心设计原则长期保留。

### 2. 独立双轴 Review

`review-it` 将评审分成两个独立维度。

- **Standards**：工程规范、可维护性、代码质量。
- **Spec**：需求完整性、行为正确性、范围偏离。

这是我最喜欢的设计之一。很多 AI Review 过于关注代码写得是否漂亮，却容易忽略需求有没有真正实现。

建议继续强化独立上下文和证据要求。

### 3. 三种执行模式划分合理

| 模式 | 适用场景 |
|---|---|
| `implement-it` | 单个明确任务 |
| `loop-it` | 多个串行任务 |
| `graph` | 具有依赖关系的并行任务 |

尤其是 `graph` 使用独立 worktree、波次屏障、统一集成分支，避免多个 Agent 同时向主分支交付，这是正确的方向。

### 4. 仓库级统一契约

`docs/agents/workflow.md` 是一个很好的设计。

它让不同 Skills 共享仓库配置，减少重复探测、重复询问以及命令不一致的问题。

### 5. 对 Skill 长度有约束

当前项目对 `SKILL.md` 设置了 160 行限制，并通过 references 渐进式加载额外内容。

这个约束值得保留。Skill 的质量和篇幅并不成正比，过多指令反而容易降低执行稳定性。

## 三、需要优先解决的问题

以下按照实际影响排序。

### P0：`loop-it` 的依赖任务可能无法获得前置任务代码

涉及 [loop-it/SKILL.md](../skills/loop-it/SKILL.md) 和 [state-and-recovery.md](../skills/loop-it/references/state-and-recovery.md)。

当前设计：

1. 每个 Issue 都从默认分支创建新分支。
2. 默认只提交，不合并。
3. 前置 Issue 状态为 `done` 时，允许执行后续任务。

假设有两个任务：

```text
#1 实现用户 Repository
#2 实现用户 Service，依赖 #1
```

实际执行结果：

```text
main ──●────────────────────────
       ├── feat/issue-1-repository ✓ done
       │
       └── feat/issue-2-service
                 ↑
             缺少 #1 的代码
```

我在临时 Git 仓库中复现了这一行为，第二个分支确实无法访问第一个分支新增的文件。

这里混淆了两个概念：

- 任务已经实现。
- 任务的代码已经对后续任务可见。

#### 建议

让 `loop-it` 和 `graph` 共用集成分支模型。

```text
main ──●───────────────────────────────
       │
       └── integration/feature
              │
              ├── issue-1 ── merge
              │                 │
              ├─────────────────●
              │                 │
              └── issue-2 ───── merge
```

甚至可以统一为一个执行模型：

```text
loop-it = DAG Executor(concurrency=1)
graph   = DAG Executor(concurrency=N)
```

保留两个面向用户的入口，底层共用执行规则。

**这是我认为最应该优先修复的问题。**

### P0：`review-it` 可能漏掉已经暂存的代码

涉及 [review-it/SKILL.md](../skills/review-it/SKILL.md)。

当前要求：

```bash
git diff
```

加上 untracked files。

但 `git diff` 默认不包含已经 staged 的修改。

我实际验证了以下场景：

```bash
touch api.py
git add api.py
```

| 检查方式 | 结果 |
|---|---|
| `git diff --name-only` | 空 |
| `git ls-files --others --exclude-standard` | 空 |
| `git diff HEAD --name-only` | `api.py` |

这意味着独立 Reviewer 可能完全看不到已经暂存的变更。

#### 建议

明确区分评审对象。

| 场景 | 获取方式 |
|---|---|
| 工作区全部修改 | `git diff HEAD` + untracked |
| 已暂存修改 | `git diff --cached` |
| 分支修改 | `git diff <base>...HEAD` |
| 分支及未提交修改 | `git diff <merge-base>` + untracked |

同时记录评审所对应的 commit SHA 或工作区快照，防止评审通过后代码发生变化却继续沿用原来的结论。

### P1：`graph` 和 `loop-it` 不应该擅自解除硬依赖

涉及 [graph/SKILL.md](../skills/graph/SKILL.md) 和 [loop-it/SKILL.md](../skills/loop-it/SKILL.md)。

目前存在这样的指令：

> Cycles: warn and break by lowest node ID.

以及：

> Dangling deps: warn and drop nonexistent IDs.

这对于真实工程任务有较高的正确性风险。

例如：

```text
#10 数据库结构调整
#11 数据迁移
#12 新版本服务上线
```

如果依赖关系存在错误，Agent 按照 Issue ID 强行打破依赖，很可能产生错误的执行顺序。

#### 建议

引入两类依赖。

| 类型 | 来源 | 处理方式 |
|---|---|---|
| Hard dependency | Issue 明确声明的前置条件 | 不允许自动删除 |
| Soft dependency | 文件冲突、资源竞争、调度优化 | 允许重新安排 |

遇到异常时：

- 硬依赖成环，标记 `blocked`，输出完整环路。
- 依赖不存在，先查询是否已经关闭或位于任务集合之外。
- 无法确认的依赖，保留阻塞状态。
- 仅对软依赖进行自动调整。

其他无关的任务仍然可以继续执行。

### P1：Local Issue 的数据格式没有完全统一

涉及：

- [tracker-local.md](../skills/goal-workflow-setup/references/tracker-local.md)
- [to-issues/SKILL.md](../skills/to-issues/SKILL.md)
- [loop-it/SKILL.md](../skills/loop-it/SKILL.md)
- [ship-it/SKILL.md](../skills/ship-it/SKILL.md)

Local 模板定义的是：

```markdown
## Blocked by
#01, #02

## Status
open
```

但 `loop-it` 和 `graph` 重点描述的解析格式是：

```text
Blocked by: #1, #2
```

而 `ship-it` 又要求：

```markdown
## Status: done
```

另外，本地 Issue 按 feature 目录分别编号。

```text
.goal-workflow/issues/
├── login/
│   └── 01-user.md
└── payment/
    └── 01-order.md
```

`.loop-state.json` 的示例使用纯数字 ID，在跨 feature 执行时存在歧义。

#### 建议

Local Issue 使用统一的 YAML Frontmatter。

```markdown
---
id: login/01
title: 用户登录
status: open
priority: high
depends_on:
  - account/02
---

## Description

...

## Acceptance Criteria

- [ ] ...
```

机器读取结构化字段，人类阅读 Markdown 正文。

GitHub、GitLab、Local 最终转换成相同的内部 Issue 数据结构。

### P1：`implement-it`、`loop-it`、`graph` 的职责存在重叠

目前 `implement-it` 已经包含：

```text
TDD → Verify → Independent Review → Commit
```

而 `loop-it` 又执行：

```text
implement-it → Independent Review → Commit
```

`graph` 则要求节点执行 `implement-it` 的部分步骤，再进行统一 Review。

加上 `review-it` 内部还会创建两个评审 Agent，容易出现：

- 重复 Review。
- 重复执行完整测试。
- 多层嵌套创建 Agent。
- 重复提交。
- 不同层级对任务完成条件理解不一致。
- Token 成本增加。

#### 建议

明确 `implement-it` 的调用模式。

```text
/implement-it #123
/implement-it #123 --worker
```

| 能力 | standalone | worker |
|---|---|---|
| TDD | ✓ | ✓ |
| 相关测试 | ✓ | ✓ |
| 完整验证 | ✓ | 由编排器决定 |
| 独立评审 | ✓ | 由编排器负责 |
| Commit | ✓ | 按编排器约定 |
| Ship | ✗ | ✗ |

每个阶段只指定一个负责人，尤其是 Review、Commit、Ship。

### P1：`ship-it` 的触发范围过大

[ship-it/SKILL.md](../skills/ship-it/SKILL.md) 的触发词包括：

```text
提交代码
创建PR
合入
关闭issue
```

但完整流程会执行：

```text
Commit → Push → Create PR → Merge → Close Issue
```

用户说“创建 PR”，通常只授权到创建 PR 这一步。当前 Skill 缺少明确的停止边界。

#### 建议

支持分阶段交付。

```bash
/ship-it --commit
/ship-it --push
/ship-it --pr
/ship-it --merge
/ship-it --close
/ship-it --all
```

对于自然语言，按照明确表达的意图执行。

| 用户指令 | 执行终点 |
|---|---|
| 帮我提交代码 | Commit |
| 推送到远程 | Push |
| 创建 PR | Create PR |
| 合并这个 PR | Merge |
| 完成交付并关闭 Issue | Close |

同时需要明确 Local tracker 的独立路径，避免执行不适用于本地仓库的 `git push`、创建 PR 和 `git pull`。

## 四、逐个 Skill 的改进建议

以下是对 17 个 Skills 的设计建议，其中辅助 Skills 的建议属于后续优化方向。

| Skill | 建议 |
|---|---|
| `goal-workflow-setup` | 增加契约版本号、能力探测、重复执行时的增量更新 |
| `understand` | 增加增量分析模式，记录分析对应的 Git SHA |
| `code-to-spec` | 区分已观察行为、推断行为、未知行为，避免将现有 Bug 固化成需求 |
| `prd` | 明确非目标、成功指标、未决问题，支持轻量模式 |
| `spec` | 给需求和验收条件分配稳定 ID，关联测试和 Issue |
| `to-issues` | 统一依赖格式，增加重复执行时的去重和更新机制 |
| `implement-it` | 增加 worker 模式，明确测试失败基线和停止条件 |
| `loop-it` | 优先修复依赖代码不可见、断点恢复和分支复用问题 |
| `graph` | 增加状态 Schema、循环依赖阻塞、失败恢复和集成失败处理 |
| `review-it` | 修复 staged diff 遗漏，绑定评审快照，明确严重程度 |
| `verify-it` | 建立统一证据格式，使其他 Skills 可以直接消费验证结果 |
| `debug-it` | 明确根因证据、最小复现、回归测试三个必要产物 |
| `smell` | 根据实际影响与修改收益排序，避免机械套用坏味道目录 |
| `refactor` | 明确行为保持约束，增加重构前后的行为对照验证 |
| `walkthrough` | 增加证据索引，支持从验收条件跳转到测试及演示结果 |
| `ship-it` | 增加分阶段交付、已有 PR 检测和重复执行保护 |
| `retro-it` | 将复盘经验转换成可执行检查、测试或仓库规范 |

## 五、架构层面最建议做的四件事

### 1. 建立统一的 Workflow Contract

现在已有：

```text
docs/agents/workflow.md
```

建议进一步扩展，让仓库配置能够被程序稳定读取。

```yaml
version: 1

repository:
  default_branch: main

tracker:
  type: github
  host: github.com

checks:
  build: go build ./...
  test: go test ./...
  lint: golangci-lint run

execution:
  concurrency: 3
  max_retries: 2

review:
  independent: true
  max_rounds: 2

delivery:
  auto_merge: false
  auto_close: false
```

可以直接嵌入现有 `workflow.md` 的 Frontmatter，继续保留 Markdown 说明，避免产生两个配置源。

### 2. 统一任务状态机

当前 `loop-it` 和 `graph` 各自维护状态，且 `done`、`merged`、`shipped` 的含义存在差异。

建议统一生命周期。

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Blocked
    Blocked --> Pending
    Pending --> Implementing
    Implementing --> Verifying
    Verifying --> Reviewing
    Reviewing --> Implementing: 需修改
    Reviewing --> Approved
    Approved --> Integrated
    Integrated --> Shipped
    Shipped --> [*]

    Implementing --> Failed
    Verifying --> Failed
    Reviewing --> Failed
    Failed --> Pending: 重试
```

尤其要区分：

| 状态 | 含义 |
|---|---|
| `approved` | 实现完成并通过独立评审 |
| `integrated` | 已进入集成分支，后续任务可以使用 |
| `shipped` | 已完成目标分支交付 |

依赖任务应该根据代码是否可见来决定能否启动。

### 3. 将确定性操作从 Prompt 下沉到脚本

这是我认为项目未来最值得投入的方向。

目前一些高度确定性的操作仍然依赖 Agent 阅读自然语言并自行执行。

例如：

- Issue 依赖解析。
- DAG 拓扑排序。
- 循环依赖检测。
- 状态文件校验。
- 断点恢复。
- Git 分支关系检查。
- Review Diff 范围计算。
- 验证结果汇总。

这些工作更适合由程序执行。

建议逐步增加一个轻量的公共工具库。

```text
scripts/
├── validate.py
├── generate_docs.py
└── workflow/
    ├── contract.py
    ├── issue.py
    ├── dag.py
    ├── state.py
    ├── git.py
    └── evidence.py
```

Agent 负责理解需求、设计方案、编码、判断和处理例外。脚本负责计算、解析、状态转换和一致性校验。

需要注意独立 Skill 的安装方式，公共脚本必须随安装包可达，不能假设用户总是克隆整个仓库。

### 4. 建立 Skill 行为测试体系

我运行了项目现有的验证命令。

```bash
python3 scripts/validate.py
```

结果：

```text
OK: 17/17 skills validated
(all <= 160 lines, links ok, 0 banned patterns,
 scripts ok, docs in sync)
```

现有 CI 对文件结构、链接、语法和文档同步提供了很好的保障。

但前面提到的依赖分支问题和 staged diff 问题都能通过这些检查。

建议新增行为测试。

```text
tests/
├── fixtures/
│   ├── local-tracker/
│   ├── dependency-chain/
│   ├── cyclic-dependencies/
│   └── dirty-repository/
├── test_dag.py
├── test_state.py
├── test_review_scope.py
└── test_resume.py

evals/
├── implement-it/
├── loop-it/
├── graph/
├── review-it/
└── ship-it/
```

优先覆盖以下场景：

| 测试场景 | 预期行为 |
|---|---|
| A → B，默认不交付 | B 可以访问 A 的代码 |
| A → B → A | 正确报告循环依赖 |
| Issue 引用了不存在的任务 | 保留阻塞状态 |
| 只有 staged 修改 | Review 能看到全部修改 |
| Review 后代码发生变化 | 原评审结论失效 |
| 执行过程中断 | 恢复后不重复实现 |
| 两个 feature 都有 `01` | 状态互不覆盖 |
| 用户只要求创建 PR | 不自动合并 |
| 集成测试失败 | 不启动依赖该结果的下一波任务 |
| 无 subagent 能力 | 明确报告独立评审受阻 |

## 六、是否需要增加新的 Skills

建议近期控制数量，优先提高现有 Skills 的组合可靠性。

如果考虑新增，下面三个比较有价值。

### `goal`

统一入口，识别任务类型并选择最合适的工作流。

```bash
goal 给系统增加 OAuth 登录
goal 修复订单偶发重复扣款问题
goal 理解这个项目的架构
goal 完成当前 milestone 中的所有任务
```

用户无需预先掌握 17 个 Skills 的组合方式。

### `/status`

查看当前工作流状态。

```text
Feature: OAuth Login
Progress: 5/8

✓ #01 数据模型
✓ #02 Provider 接口
✓ #03 GitHub OAuth
✓ #04 Google OAuth
✓ #05 Session 管理
● #06 登录页面
○ #07 集成测试
⊘ #08 发布文档
```

统一读取串行和并行执行状态，展示阻塞原因、待评审任务及下一步。

### `/resume`

统一恢复中断任务，包括：

- 已提交但未评审。
- 已评审但未集成。
- 测试失败。
- Worktree 残留。
- PR 已创建但尚未合并。

如果状态机设计得足够好，`/resume` 也可以作为 `goal --resume` 提供，无需独立增加 Skill。

## 七、建议的演进路线

| 优先级 | 工作内容 | 目标 |
|---|---|---|
| P0 | 修复 loop-it 分支依赖、review-it 暂存区遗漏 | 保证实现和评审正确 |
| P1 | 统一 Issue 格式、硬依赖处理、交付授权范围 | 保证跨 Skill 一致性 |
| P1 | 明确 worker 模式及 Review 责任边界 | 减少重复执行 |
| P2 | 统一状态机、恢复机制、公共脚本 | 提升可靠性 |
| P2 | 增加行为测试和 Agent Evals | 防止工作流回归 |
| P3 | 增加 `goal`、`/status` 等统一入口 | 降低使用门槛 |

## 八、总体评价

以下评分是基于本次静态审查和局部实证的主观判断。

| 维度 | 评分 |
|---|---:|
| 工作流理念 | 9/10 |
| 软件工程实践 | 9/10 |
| 生命周期覆盖 | 9/10 |
| Skill 精简程度 | 8/10 |
| 跨 Skill 契约一致性 | 6/10 |
| 异常恢复能力 | 6/10 |
| 自动化行为验证 | 5/10 |
| 长时间自主执行可靠性 | 6/10 |

**我认为这个项目已经具备一个优秀 Agent 工程框架的雏形。**

下一阶段最有价值的工作，是把现有 17 个 Skills 打磨成一套具有统一数据契约、一致状态转换、可靠恢复能力和可验证执行结果的工程系统。

尤其建议保留目前的轻量化优势。复杂性尽量放进经过测试的确定性脚本，Skills 继续保持简洁，专注于指导 Agent 做出正确的工程判断。

本次仅进行了审查和验证，没有修改项目文件。
