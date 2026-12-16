# goal-workflow

[English](./README.md) | 简体中文

一套 AI 驱动的研发工作流，从需求到代码交付，全程在 Claude Code 中完成。

```
/prd  →  /prd-to-spec (可选)  →  /to-issues  →  /loop-it (→ /goal → /review-it → /walkthrough → /ship-it)×N
```

<p align="center">
  <img src="docs/workflow.png" alt="Goal Workflow 信息图" width="800">
</p>

## 安装

```bash
npx skills add smallnest/goal-workflow
```

## 技能列表

| 命令 | 说明 |
|------|------|
| `/prd` | 生成 PRD 需求文档 |
| `/prd-to-spec` | 将 PRD 转化为技术设计方案（可选） |
| `/to-design` | 从 PRD 生成设计提案（Go proposal 风格） |
| `/to-issues` | 将 PRD/SPEC 拆解为 Issue 并创建卡片 |
| `/loop-it` | 批量实现所有 Issue，支持检查点恢复 |
| `/graph` | 把任务/PRD 转成依赖图并并发实现各节点 |
| `/goal` | 端到端实现 Issue（Claude Code 内置） |
| `/review-it` | 自动化代码审查（双轴规范/需求审查 + 可选对抗实证模式 + 可选作者评估） |
| `/understand` | 将本次（AI）新生成的改动变成可交互的审阅网页 |
| `/ship-it` | 提交、PR（含 Before/After 证据与 Merge Danger 评估）、合入、关闭 Issue |
| `/walkthrough` | Phase-2 走查文档：变更摘要、验证证据、可视化证明、评审门禁 |
| `/debug-it` | 系统化 Bug 诊断与根因修复（红灯闭环 → 最小化 → 多假设 → 回归实证） |
| `/retro-it` | 会话复盘与工程防呆固化（架构/类型/Lint 优先于文档规则） |
| `/verify-it` | 为项目生成并持续维护 `verify-<app>` 端到端验证技能与特性地图 |
| `/humanize-it` | 文档去 AI 味改写 |
| `/article-icons` | 为文章配内联 SVG 图标 |
| `/listenhub-tts` | ListenHub 文本转语音 |
| `/insight-diagram` | UML 与架构图生成 |
| `/design-it` | 把需求转成自包含的 HTML 设计文档 |
| `/code-to-spec` | 逆向生成项目规格文档 |
| `/refactor` | 专家级代码重构（Fowler 目录） |
| `/modern-go` | Go 代码现代化改造（35+ 条规则） |
| `/smell` | 检测架构反模式、浅模块、代码坏味道和复杂度热点 |

## 文档

完整使用指南：[docs/index.html](docs/index.html)

## 许可证

MIT