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
| [`/goal-workflow-setup`](./skills/goal-workflow-setup/SKILL.md) | 仓库一次初始化：探测 Issue 平台、默认分支与构建/测试/Lint 命令 |
| [`/prd`](./skills/prd/SKILL.md) | 仓库取证 + 决策树分轮拷问 + 领域建模生成 PRD（可选 `--strict` EARS/DbC） |
| [`/spec`](./skills/spec/SKILL.md) | 去 AI 废话的技术 SPEC 与设计取舍（含测试接缝、备选方案及兼容性代价） |
| [`/to-issues`](./skills/to-issues/SKILL.md) | 按垂直追踪弹切片拆解 Issue 并显式声明依赖边（GitHub/GitLab/Local） |
| [`/implement-it`](./skills/implement-it/SKILL.md) | 单 Issue 接缝优先垂直 TDD 实现，完成后交由独立上下文评审 |
| [`/loop-it`](./skills/loop-it/SKILL.md) | 带检查点恢复的串行批处理循环（实现与评审均在独立新鲜上下文运行） |
| [`/graph`](./skills/graph/SKILL.md) | 基于依赖图并发执行各波次并合入单条集成支路，最后统一独立评审 |
| [`/review-it`](./skills/review-it/SKILL.md) | 独立评审门禁：并行双轴审查（规范 vs 需求）+ 可选对抗实证 / `--strict` |
| [`/ship-it`](./skills/ship-it/SKILL.md) | 提交、创建 PR/MR（含实证与风险评估）、合入并回写 Issue 总结 |

### 工程配套技能

| 命令 | 说明 |
|------|------|
| [`/debug-it`](./skills/debug-it/SKILL.md) | 系统化 Bug 与性能退化诊断：红灯闭环 → 最小化 → 多假设 → 根因回归 |
| [`/verify-it`](./skills/verify-it/SKILL.md) | 生成并持续维护项目级 `verify-<app>` 端到端验证技能与特性地图 |
| [`/retro-it`](./skills/retro-it/SKILL.md) | 会话复盘与结构化防呆固化（架构/类型/Lint/测试优先于文档） |
| [`/walkthrough`](./skills/walkthrough/SKILL.md) | Phase-2 走查报告（先说人话、验证证据溯源标注、含目录侧栏 HTML） |
| [`/understand`](./skills/understand/SKILL.md) | 将新生成的代码变更渲染为交互式双栏审阅网页（含伪代码/调用树视图） |
| [`/code-to-spec`](./skills/code-to-spec/SKILL.md) | 从现有项目代码逆向提炼贴合实际的规格文档 |
| [`/smell`](./skills/smell/SKILL.md) | 上下文校验的架构坏味道、复杂度与可选 `--audit` 演化审计 |
| [`/refactor`](./skills/refactor/SKILL.md) | 特征测试护航的小步手术式重构（含反过度抽象检查） |

### 技能可选模式

| 模式 / 参数 | 所属技能 | 适用场景与增强能力 |
|-------------|----------|--------------------|
| [`/prd --strict`](./skills/prd/references/formal-spec.md) | [`/prd`](./skills/prd/SKILL.md) | 形式化 5 种 EARS 句式 + 契约式设计（前置 / 后置 / 不变式） |
| [`/loop-it --ship`](./skills/loop-it/SKILL.md) | [`/loop-it`](./skills/loop-it/SKILL.md) | 显式开启每张卡片评审通过后的自动交付（提 PR/MR、CI、合入与关单） |
| [`/review-it --adversarial`](./skills/review-it/SKILL.md) | [`/review-it`](./skills/review-it/SKILL.md) | 实证对抗审查：用复现脚本与性质/模糊测试探针直接击穿实现 |
| [`/review-it --strict`](./skills/review-it/references/formal-gate.md) | [`/review-it`](./skills/review-it/SKILL.md) | 严格形式化验收门禁：双向追溯矩阵、证据等级与遗留风险台账 |
| [`/smell --audit`](./skills/smell/references/audit-trajectory.md) | [`/smell`](./skills/smell/SKILL.md) | 演化轨迹与言行落差审计：Git 惯性坏习惯、说做不符与 6 个月腐化推演 |
| [`/verify-it (Mode A / Mode B)`](./skills/verify-it/SKILL.md) | [`/verify-it`](./skills/verify-it/SKILL.md) | 双模式切换：Mode A（首次生成 `verify-<app>`）与 Mode B（实测巡检防漂移） |
| [`/understand --base / --out / --reset`](./skills/understand/SKILL.md) | [`/understand`](./skills/understand/SKILL.md) | 自定义对比基准（`--base`）、产物目录（`--out`）或重置缓存标注（`--reset`） |
<!-- SKILLS:END -->

## 仓库自检

- 从 `SKILL.md` frontmatter 重新生成 README 技能表与双语网站：`python3 scripts/generate_docs.py`
- 校验 frontmatter、行数上限（单 `SKILL.md` `<= 160` 行）、引用路径、脚本与文档同步：`python3 scripts/validate.py`

## 文档网站

完整双语指南：[docs/index.html](docs/index.html)（[简体中文](docs/index_cn.html) · [English](docs/index_en.html)）

## 许可证

MIT
