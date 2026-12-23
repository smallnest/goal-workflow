# goal-workflow

[English](./README.md) | 简体中文

一套精简、闭环的 AI 驱动软件工程工作流：从仓库初始化与需求深挖，到垂直切片 Issue、TDD 实现、独立双轴评审与规范交付。

```text
/goal-workflow-setup (一次初始化)
  ↓
/prd → /spec (可选) → /to-issues
  ↓
/implement-it (单任务) | /loop-it (串行批处理) | /graph (并发 DAG → 集成支路)
  ↓
/review-it (独立双轴 + 可选对抗实证) → /ship-it
```

<p align="center">
  <img src="docs/workflow_cn.svg" alt="Goal Workflow 流程图" width="840">
</p>

## 快速开始

> ⚡ **5 分钟快速上手 + Matt's Skills / pstack 迁移指南：**[docs/quickstart.html](docs/quickstart.html)

```bash
npx skills add smallnest/goal-workflow
```

1. 在目标仓库首次运行时执行 `/goal-workflow-setup`，自动探测默认分支、Issue 平台（`github` / `gitlab` / `local`）与构建测试命令，写入唯一工作流契约 `docs/agents/workflow.md`。
2. 按任务规模选择执行路径：
   - **单任务直出：** `/prd`（可选）→ `/implement-it` → `/ship-it`
   - **多卡片顺序推进：** `/prd` → `/spec` → `/to-issues` → `/loop-it`
   - **多模块并发开发：** `/prd` → `/spec` → `/to-issues` → `/graph`（波次内并发，屏障合入单条集成支路）
   - **疑难排障：** `/debug-it` → `/review-it` → `/retro-it`

## 技能列表

<!-- SKILLS:START -->
### 核心交付主链

| 命令 | 说明 |
|------|------|
| [`/goal`](./skills/goal/SKILL.md) | 按目标选择工作流，支持 `--plan`、`--execute`、`--resume` 和只读 `--status` |
| [`/goal-workflow-setup`](./skills/goal-workflow-setup/SKILL.md) | 版本化、可增量更新的仓库契约：平台、校验命令、执行与交付策略 |
| [`/prd`](./skills/prd/SKILL.md) | 仓库取证 + 决策树分轮拷问 + 领域建模生成 PRD（可选 `--strict` EARS/DbC） |
| [`/spec`](./skills/spec/SKILL.md) | 去 AI 废话的技术 SPEC 与设计取舍（含测试接缝、备选方案及兼容性代价） |
| [`/to-issues`](./skills/to-issues/SKILL.md) | 垂直切片 Issue：硬依赖、软排序提示、稳定 ID 与幂等发布 |
| [`/implement-it`](./skills/implement-it/SKILL.md) | 接缝优先垂直 TDD：独立模式交由独立评审，`--worker` 模式交给编排器集成 |
| [`/loop-it`](./skills/loop-it/SKILL.md) | 单条功能集成分支上的可恢复串行 DAG 执行器 |
| [`/graph`](./skills/graph/SKILL.md) | 波次并发执行：硬/软依赖、集成验证与评审、回滚恢复 |
| [`/review-it`](./skills/review-it/SKILL.md) | 绑定 Git 快照的独立双轴评审（覆盖暂存、未暂存与未跟踪文件） |
| [`/ship-it`](./skills/ship-it/SKILL.md) | 分阶段授权交付：提交、推送、创建 PR/MR、合入、关闭按请求停点执行 |

### 工程配套技能

| 命令 | 说明 |
|------|------|
| [`/debug-it`](./skills/debug-it/SKILL.md) | 系统化 Bug 与性能退化诊断：红灯闭环 → 最小化 → 多假设 → 根因回归 |
| [`/verify-it`](./skills/verify-it/SKILL.md) | 生成/维护 `verify-<app>`，输出机器可读验证证据 |
| [`/retro-it`](./skills/retro-it/SKILL.md) | 会话复盘与结构化防呆固化（架构/类型/Lint/测试优先于文档） |
| [`/walkthrough`](./skills/walkthrough/SKILL.md) | Phase-2 走查报告：先说人话 + 验收证据索引 + 侧栏 HTML |
| [`/understand`](./skills/understand/SKILL.md) | 带范围哈希与过期快照告警的交互式变更审阅网页 |
| [`/code-to-spec`](./skills/code-to-spec/SKILL.md) | 带证据标签、增量更新与缺陷隔离的逆向规格文档 |
| [`/smell`](./skills/smell/SKILL.md) | 上下文校验的架构坏味道、复杂度与可选 `--audit` 演化审计 |
| [`/refactor`](./skills/refactor/SKILL.md) | 小步重构：基线行为契约 + 前后对照验证 |
| [`/superman`](./skills/superman/SKILL.md) | 超人模式：5 条极限工程指令 |

### 技能可选模式

| 模式 / 参数 | 所属技能 | 适用场景与增强能力 |
|-------------|----------|--------------------|
| [`/prd --strict`](./skills/prd/references/formal-spec.md) | [`/prd`](./skills/prd/SKILL.md) | 形式化 5 种 EARS 句式 + 契约式设计（前置 / 后置 / 不变式） |
| [`/prd --lite`](./skills/prd/SKILL.md) | [`/prd`](./skills/prd/SKILL.md) | 只写目标、边界和可观察的验收标准 |
| [`/spec --lite`](./skills/spec/SKILL.md) | [`/spec`](./skills/spec/SKILL.md) | 只写目标、边界和可观察的验收标准 |
| [`/loop-it --pr`](./skills/loop-it/SKILL.md) | [`/loop-it`](./skills/loop-it/SKILL.md) | 推送并创建一个批次 PR/MR |
| [`/loop-it --ship`](./skills/loop-it/SKILL.md) | [`/loop-it`](./skills/loop-it/SKILL.md) | 整批评审通过后统一交付到合并为止 |
| [`/graph --pr`](./skills/graph/SKILL.md) | [`/graph`](./skills/graph/SKILL.md) | 推送并创建一个批次 PR/MR |
| [`/graph --ship`](./skills/graph/SKILL.md) | [`/graph`](./skills/graph/SKILL.md) | 整批评审通过后统一交付到合并为止 |
| [`/review-it --adversarial`](./skills/review-it/SKILL.md) | [`/review-it`](./skills/review-it/SKILL.md) | 实证对抗审查：用复现脚本与性质/模糊测试探针直接击穿实现 |
| [`/review-it --strict`](./skills/review-it/references/formal-gate.md) | [`/review-it`](./skills/review-it/SKILL.md) | 严格形式化验收门禁：双向追溯矩阵、证据等级与遗留风险台账 |
| [`/smell --audit`](./skills/smell/references/audit-trajectory.md) | [`/smell`](./skills/smell/SKILL.md) | 演化轨迹与言行落差审计：Git 惯性坏习惯、说做不符与 6 个月腐化推演 |
| [`/verify-it (Mode A / Mode B)`](./skills/verify-it/SKILL.md) | [`/verify-it`](./skills/verify-it/SKILL.md) | 双模式切换：Mode A（首次生成 `verify-<app>`）与 Mode B（实测巡检防漂移） |
| [`/understand --base / --out / --reset`](./skills/understand/SKILL.md) | [`/understand`](./skills/understand/SKILL.md) | 自定义对比基准（`--base`）、产物目录（`--out`）或重置缓存标注（`--reset`） |
<!-- SKILLS:END -->

## 超人模式（`/superman`）

超人模式把 5 条极限工程指令打包成一个按需调用的技能。调用 `/superman` 即可发起集中攻坚或刻意做一次超越日常标准的全面打磨；技能本身只包含这 5 条规则：

1. 把本项目相关代码的性能提升 100 倍。
2. 删掉一半代码，同时保留所有功能。
3. 找出所有潜在的边界条件和逻辑漏洞。
4. 假设你有无限时间，重新审视本项目整个技术方案。
5. 以顶级工程师的标准，把本项目相关项目重新打磨一遍。

## 仓库自检

- 从 `SKILL.md` frontmatter 重新生成 README 技能表与双语网站：`python3 scripts/generate_docs.py`
- 校验 frontmatter、行数上限（单 `SKILL.md` `<= 160` 行）、引用路径、脚本与文档同步：`python3 scripts/validate.py`
- 使用 Python 3.11+。修改 `scripts/workflow/` 后运行 `python3 scripts/sync_skill_scripts.py` 同步独立技能，再运行 `python3 evals/run.py` 离线评测。

## 文档网站

完整双语指南：[docs/index.html](docs/index.html)（[简体中文](docs/index_cn.html) · [English](docs/index_en.html)）

## 许可证

MIT
