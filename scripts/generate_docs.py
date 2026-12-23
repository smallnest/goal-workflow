#!/usr/bin/env python3
"""Single-source documentation generator for goal-workflow.

Reads canonical skill order from .claude-plugin/plugin.json and frontmatter from
each skills/<name>/SKILL.md, then updates README.md, README_CN.md,
docs/index_en.html, and docs/index_cn.html. Supports --check for CI.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_JSON = ROOT / ".claude-plugin" / "plugin.json"
GITHUB_BLOB_BASE = "https://github.com/smallnest/goal-workflow/blob/master/skills"

# Per-skill bilingual documentation specification.
# Every canonical skill in .claude-plugin/plugin.json must appear here.
SKILL_DOCS: dict[str, dict[str, object]] = {
    "goal": {
        "cat": "core",
        "en_short": "Route a goal with `--plan`, `--execute`, `--resume` or read-only `--status`",
        "cn_short": "按目标选择工作流，支持 `--plan`、`--execute`、`--resume` 和只读 `--status`",
        "en_purpose": "Choose the next skill from user intent, artifacts and checkpoints.",
        "cn_purpose": "根据用户意图、已有文档和检查点选择下一项技能。",
        "triggers": "`/goal`, `/goal --status`, `/goal --resume`",
        "en_io": "Goal and constraints → one next skill or a progress report",
        "cn_io": "目标与约束 → 下一项技能或进度报告",
        "en_rules": ["Plan when intent is unclear. Use `--execute` for implementation or debugging.",
                     "Resume the matching runner without restoring delivery permissions."],
        "cn_rules": ["意图不明时默认规划，`--execute` 进入实现或调试。",
                     "恢复对应编排器的进度，交付需要本次授权。"],
        "example": "/goal --plan Add login throttling",
    },
    "goal-workflow-setup": {
        "cat": "core",
        "en_short": "Versioned, incrementally updatable repo contract for tracker, checks, execution and delivery",
        "cn_short": "版本化、可增量更新的仓库契约：平台、校验命令、执行与交付策略",
        "en_purpose": "Creates or updates one versioned repository contract (`docs/agents/workflow.md`) with structured frontmatter for tracker, checks, domain docs, execution/review limits, delivery defaults, and verification skills.",
        "cn_purpose": "创建或增量更新唯一的版本化仓库契约（`docs/agents/workflow.md`），用结构化 Frontmatter 统一平台、校验命令、领域文档、执行/评审上限、交付默认值与验证技能。",
        "triggers": "`/goal-workflow-setup`, `setup goal-workflow`, `初始化工作流`, `配置工作流`",
        "en_io": "Reads git remote, default branch, build manifests, `GLOSSARY.md`, `docs/adr/` → writes `docs/agents/workflow.md` + `## Goal Workflow` pointer",
        "cn_io": "读取 git remote、默认分支、构建配置、`GLOSSARY.md`、`docs/adr/` → 写入 `docs/agents/workflow.md` 与 `## Goal Workflow` 指针",
        "en_rules": [
            "Probes the repository first and updates existing version-1 contracts incrementally while preserving custom sections; refuses unsafe version downgrades.",
            "Stores machine-readable defaults in YAML frontmatter with `auto_merge` and `auto_close` false by default.",
            "Supports GitHub (`gh`), GitLab (`glab`, including self-hosted), and namespaced Local markdown Issues.",
        ],
        "cn_rules": [
            "先探测代码库，再对已有 v1 契约做增量更新并保留自定义段落；不允许不安全的版本降级。",
            "用 YAML Frontmatter 固化机器可读默认值，其中 `auto_merge` 与 `auto_close` 默认关闭。",
            "支持 GitHub（`gh`）、GitLab（`glab`，含自建实例）与带命名空间 ID 的本地 Markdown Issue。",
        ],
        "example": "/goal-workflow-setup",
    },
    "prd": {
        "cat": "core",
        "en_short": "Codebase-grounded frontier grilling + domain sharpening -> PRD (`--strict` EARS/DbC)",
        "cn_short": "仓库取证 + 决策树分轮拷问 + 领域建模生成 PRD（可选 `--strict` EARS/DbC）",
        "en_purpose": "Grounds in the codebase first, restates the problem, runs relentless dependency-frontier grilling with active domain/glossary sharpening and candid pushback, then authors a falsifiable PRD with a mandatory E2E story.",
        "cn_purpose": "先自查代码库与术语表并复述问题，再按决策树 frontier 分轮拷问、澄清领域状态并坦诚挑战冗余范围，最终生成含可证伪验收标准与端到端测试故事的 PRD（不擅自写实现）。",
        "triggers": "`/prd`, `create a prd`, `写PRD`, `需求文档`, `--strict`",
        "en_io": "Feature idea + codebase exploration → `tasks/prd-<feature>.md` (+ `GLOSSARY.md` if confirmed)",
        "cn_io": "需求描述 + 仓库探索 → `tasks/prd-<feature>.md`（及确认后的 `GLOSSARY.md`）",
        "en_rules": [
            "Settles codebase facts itself, frames the problem upfront, and pushes back candidly against scope bloat or code/glossary contradictions.",
            "Grills unresolved decisions by dependency frontier in rounds (with `references/grilling-guide.md`) until empty, sharpening domain terms and state models inline.",
            "Assigns stable `US-*`, `FR-*`, and `AC-*` IDs, requires measurable goals, explicit Non-Goals, and surfaced assumptions.",
            "Authors from `references/prd-template.md`, runs a `references/unslop-guide.md` pass to cut vanity goals and AI filler, and supports `--strict` EARS + DbC.",
        ],
        "cn_rules": [
            "仓库事实由 Agent 自查，开局先复述核心问题与约束，对需求膨胀或与代码/术语冲突处坦诚提出裁剪建议。",
            "按决策树 frontier 分轮拷问直至分叉收敛（复杂场景加载 `references/grilling-guide.md`），同步澄清领域术语与状态流转。",
            "为需求与验收条件分配稳定 `US-*`、`FR-*`、`AC-*` 标识，必填可度量目标与明确非目标，并显式列出假设。",
            "按 `references/prd-template.md` 输出并通过 `references/unslop-guide.md` 去废话自检（剔除空洞目标、冗余故事与 AI 套话）；`--strict` 启用 EARS + 契约式设计。",
        ],
        "example": "/prd Add task priority filtering   # or: /prd --strict Payment idempotency",
    },
    "spec": {
        "cat": "core",
        "en_short": "Unslopped technical SPEC + test seams + rejected alternatives & compatibility",
        "cn_short": "去 AI 废话的技术 SPEC 与设计取舍（含测试接缝、备选方案及兼容性代价）",
        "en_purpose": "Produces a dry, unslopped technical SPEC locking data shapes, API contracts, public test seams, plausible rejected alternatives (`Rationale`), and `Compatibility` migration costs without speculative layers.",
        "cn_purpose": "生成克制、无 AI 废话的技术 SPEC：编码前锁定数据结构、接口契约、公共测试接缝（Test Seams）、真实被放弃方案（Rationale）与兼容性迁移代价，并剔除推测性抽象与重复描述。",
        "triggers": "`/spec`, `prd-to-spec`, `to-design`, `技术方案`, `设计文档`",
        "en_io": "`tasks/prd-*.md` or conversation + codebase → `tasks/spec-<feature>.md`",
        "cn_io": "`tasks/prd-*.md` 或对话上下文 + 代码库扫描 → `tasks/spec-<feature>.md`",
        "en_rules": [
            "Sketches two shapes for real design forks, proposes 1–2 highest public test seams (catches/misses), and waits for confirmation.",
            "Preserves PRD/requirement IDs for traceability and separates observed facts from assumptions.",
            "Encodes rules in types, schemas, and state tables rather than restating PRD prose; rejects speculative wrappers and strawman rationale.",
            "Runs a mandatory `references/unslop-guide.md` pass before review to strip AI filler, synonym drift, and `TBD`s.",
        ],
        "cn_rules": [
            "遇到真实架构分叉先对比两种形态，对齐 1–2 个最高层公共测试接缝（捕获与盲区），确认后再落盘。",
            "保留 PRD/需求 ID 以维持追溯，并区分已观察事实与假设。",
            "用类型、Schema 和状态表直接编码约束而非复述 PRD；拒绝单调用方包装层、推测性扩展与稻草人备选方案。",
            "提交审阅前必跑 `references/unslop-guide.md` 去废话自检，清除 AI 套话、同义词漂移与 `TBD`。",
        ],
        "example": "/spec tasks/prd-priority-system.md",
    },
    "to-issues": {
        "cat": "core",
        "en_short": "Vertical Issues with hard blockers, soft ordering hints, stable IDs, and deduplicated publishing",
        "cn_short": "垂直切片 Issue：硬依赖、软排序提示、稳定 ID 与幂等发布",
        "en_purpose": "Decomposes a PRD/SPEC into small, independently demoable vertical slices sized for one fresh context window, ordered by blocking edges.",
        "cn_purpose": "把 PRD/SPEC 拆解为可独立演示的垂直切片（Tracer Bullets），每张卡片适配单个新鲜上下文窗口，并建立真实依赖边。",
        "triggers": "`/to-issues`, `create issues`, `拆解issue`, `生成卡片`",
        "en_io": "`tasks/prd-*.md` / `tasks/spec-*.md` → GitHub (`--blocked-by`), GitLab, or `.goal-workflow/issues/`",
        "cn_io": "`tasks/prd-*.md` / `tasks/spec-*.md` → GitHub（原生 `--blocked-by`）、GitLab 或 `.goal-workflow/issues/`",
        "en_rules": [
            "Rejects horizontal layer slices (all DB / all API / all UI); every Issue must pass the demo test.",
            "Separates hard `Blocked by` prerequisites from `Soft order` hints; cycles must be resolved before publishing.",
            "Normalizes GitHub/GitLab/Local fields, deduplicates on update, and uses namespaced Local IDs such as `login/01`.",
        ],
        "cn_rules": [
            "禁止按技术层水平切分（全建表/全写接口）；每个 Issue 必须能回答「合入后能演示什么用户行为」。",
            "严格区分硬依赖 `Blocked by` 与软排序提示 `Soft order`，存在硬依赖环时必须先修正再发布。",
            "统一 GitHub/GitLab/Local 字段，更新时去重，本地 Issue 使用 `login/01` 这类命名空间 ID。",
        ],
        "example": "/to-issues tasks/spec-priority-system.md",
    },
    "implement-it": {
        "cat": "core",
        "en_short": "Seam-first vertical TDD in standalone mode or coordinator-driven `--worker` mode",
        "cn_short": "接缝优先垂直 TDD：独立模式交由独立评审，`--worker` 模式交给编排器集成",
        "en_purpose": "Executes one Issue with baseline capture, vertical TDD, structured evidence, and scoped commits. Standalone mode requires independent review; `--worker` stops after verified commit and returns a machine-readable handoff.",
        "cn_purpose": "完成单个 Issue：记录基线、垂直 TDD、结构化证据与限定范围提交。独立模式必须独立评审；`--worker` 模式在验证并提交后返回机器可读交接结果，由编排器统一评审集成。",
        "triggers": "`/implement-it`, `implement-it`, `implement issue`, `实现issue`",
        "en_io": "Issue ID/file or SPEC + `docs/agents/workflow.md` → tested commits on feature branch",
        "cn_io": "Issue 编号/文件或 SPEC + `docs/agents/workflow.md` → 经过验证与独立评审的功能分支提交",
        "en_rules": [
            "Rejects internal-mocking tests and tautological assertions that mirror implementation logic.",
            "Separates pre-existing failures from regressions and never reports success without command output.",
            "Standalone never self-approves; worker mode has no review/ship authority and returns PASS/FAIL plus evidence.",
        ],
        "cn_rules": [
            "禁止用内部 mock 或照抄实现逻辑的自证断言敷衍测试。",
            "区分原有失败与新增回归，没有真实命令输出不得宣称完成。",
            "独立模式绝不自审放行；worker 模式不做评审或交付，只返回 PASS/FAIL 与证据。",
        ],
        "example": "/implement-it 42   # or: /implement-it .goal-workflow/issues/priority/01-schema.md",
    },
    "loop-it": {
        "cat": "core",
        "en_short": "Checkpointed serial DAG runner on one feature integration branch",
        "cn_short": "单条功能集成分支上的可恢复串行 DAG 执行器",
        "en_purpose": "Runs open Issues sequentially in hard-dependency order. Each branch starts from the reviewed feature integration tip, workers and reviewers stay isolated, and `.loop-state.json` binds commits to checkpoints for safe resume.",
        "cn_purpose": "按硬依赖顺序串行执行 Issue。每个 Issue 分支都从已评审的功能集成分支尖端创建，实现与评审上下文隔离，`.loop-state.json` 绑定提交哈希并支持安全恢复。",
        "triggers": "`/loop-it`, `loop issues`, `批量实现`, `恢复循环`",
        "en_io": "Open Issues (GitHub / GitLab / Local) → reviewed commits on one integration branch + `.loop-state.json`",
        "cn_io": "未关闭 Issue（GitHub / GitLab / Local）→ 单条集成分支上的已评审提交 + `.loop-state.json`",
        "en_rules": [
            "Hard dependency cycles and missing blockers stay blocked; soft ordering hints never block correctness.",
            "Every dependent branch is cut from the current integration tip, so prerequisite code is actually visible.",
            "Bind approval to `reviewed_sha`; rollback failed integration cleanly and preserve the Issue branch for recovery.",
        ],
        "cn_rules": [
            "硬依赖成环或缺失时保持 `blocked`；软排序提示绝不阻塞正确性。",
            "每个后续分支都从当前集成分支尖端创建，确保前置代码真实可见。",
            "审批绑定 `reviewed_sha`；集成失败时干净恢复并保留 Issue 分支。",
        ],
        "example": "/loop-it   # or: /loop-it --ship (if user explicitly asks to ship)",
    },
    "graph": {
        "cat": "core",
        "en_short": "Parallel wave runner with hard/soft edges, integrated wave review, rollback and resume",
        "cn_short": "波次并发执行：硬/软依赖、集成验证与评审、回滚恢复",
        "en_purpose": "Builds a hard-dependency DAG, executes ready nodes concurrently in isolated worktrees, merges passing branches into one integration branch at each wave barrier, then runs full checks and one unified independent review before unblocking dependents.",
        "cn_purpose": "构建硬依赖 DAG，在隔离 worktree 中并发执行就绪节点，在波次屏障处合入单一集成分支，并完成全量检查与统一独立评审后才解锁下游节点。",
        "triggers": "`/graph`, `task graph`, `parallel implement`, `并发实现`, `任务图`",
        "en_io": "PRD / SPEC / Issues → `.graph_state` + live `graph.html` + unified `feat/<task-slug>` branch",
        "cn_io": "PRD / SPEC / Issues → `.graph_state` + 实时看板 `graph.html` + 集成支路 `feat/<task-slug>`",
        "en_rules": [
            "Never breaks or drops hard-dependency cycles/missing edges; soft scheduling hints only order likely file conflicts.",
            "Runs full integration checks plus one independent `/review-it` per wave before marking nodes `integrated`.",
            "Preserves failed work on recovery branches, restores the integration tip, and re-layers `new_work` dynamically.",
        ],
        "cn_rules": [
            "绝不自动打破或丢弃硬依赖环/缺失边；软排序提示仅用于规避同文件冲突。",
            "每个波次完成全量集成检查与一次独立 `/review-it` 后，节点才标记为 `integrated`。",
            "失败提交保存在恢复分支，集成支路安全回退；支持 `new_work` 动态重排后续波次。",
        ],
        "example": "/graph tasks/spec-auth.md",
    },
    "review-it": {
        "cat": "core",
        "en_short": "Snapshot-bound independent two-axis review with exact staged/unstaged/untracked scope",
        "cn_short": "绑定 Git 快照的独立双轴评审（覆盖暂存、未暂存与未跟踪文件）",
        "en_purpose": "Pins the review target with a deterministic snapshot manifest, reruns verification, and dispatches fresh read-only Standards and Spec reviewers. Any later code change invalidates the verdict.",
        "cn_purpose": "用确定性快照清单固定评审对象，重跑验证，并派发只读的 Standards 与 Spec 新鲜评审上下文；评审后任何代码变化都会使结论失效。",
        "triggers": "`/review-it`, `code review`, `autoreview`, `--adversarial`, `--strict`",
        "en_io": "Snapshot manifest + Standards + Spec → severity-ranked separate axes + `CLEAN` / `BLOCKED` bound to SHA",
        "cn_io": "快照清单 + 仓库规范 + 需求来源 → 分级双轴发现与绑定 SHA 的 `CLEAN` / `BLOCKED`",
        "en_rules": [
            "Covers committed, staged, unstaged, and untracked changes via `review_scope.py`; never relies on bare `git diff`.",
            "Re-checks the snapshot manifest before sign-off and invalidates prior approval on any change.",
            "Uses BLOCKER/MAJOR/MINOR findings with repro evidence, keeps the two axes separate, and forbids reviewer edits.",
        ],
        "cn_rules": [
            "用 `review_scope.py` 覆盖已提交、暂存、未暂存与未跟踪文件，绝不只依赖裸 `git diff`。",
            "签收前重新校验快照清单，任何变化都会让既有结论失效。",
            "按 BLOCKER/MAJOR/MINOR 记录可复现发现，双轴分列，评审上下文禁止改代码。",
        ],
        "example": "/review-it   # or: /review-it --adversarial   /review-it --strict",
    },
    "ship-it": {
        "cat": "core",
        "en_short": "Stage-gated delivery: commit, push, PR/MR, merge, close only as explicitly authorized",
        "cn_short": "分阶段授权交付：提交、推送、创建 PR/MR、合入、关闭按请求停点执行",
        "en_purpose": "Stops at the requested delivery stage, reuses existing PR/MR records, verifies review currency and CI, and handles Local repositories without remote-only commands.",
        "cn_purpose": "只推进到用户明确授权的交付阶段，复用已有 PR/MR，确认评审仍匹配当前 SHA 与 CI 通过，并在本地仓库路径避开远端专用命令。",
        "triggers": "`/ship-it`, `commit and merge`, `创建PR`, `合入`, `关闭issue`",
        "en_io": "Reviewed candidate → receipts for authorized actions",
        "cn_io": "已评审变更 → 各授权动作的结果",
        "en_rules": [
            "Explicit actions replace defaults. `--pr` requires a published branch. `--comment` leaves the Issue open.",
            "Requires current review identity and green CI; any code change invalidates review before merge.",
            "Reuses existing PR/MR, never force-pushes, and uses separate Local merge/close behavior.",
        ],
        "cn_rules": [
            "明确动作覆盖默认配置。`--pr` 使用已推送分支，`--comment` 只评论。",
            "要求当前评审身份匹配且 CI 全绿；合并前若有代码变化必须重新评审。",
            "复用已有 PR/MR，绝不 force-push，本地仓库采用独立的合并与关闭流程。",
        ],
        "example": "/ship-it --push --pr #42",
    },
    "debug-it": {
        "cat": "companion",
        "en_short": "Red-capable loop -> minimise -> falsifiable hypotheses -> root-cause fix",
        "cn_short": "系统化 Bug 与性能退化诊断：红灯闭环 → 最小化 → 多假设 → 根因回归",
        "en_purpose": "Enforces disciplined forensics before touching code: build a fast deterministic red loop, minimise the repro, rank 3–5 falsifiable hypotheses, invoke the Two-Strike Premise Attack if 2 fixes fail, fix root causes, and lock down with a regression test.",
        "cn_purpose": "先建快速确定性红灯闭环并最小化复现，再提出 3–5 个可证伪假设逐一测量验证；同一前提连续两次修复失败立即推翻前提；只修根因不打掩耳盗铃补丁，最后锁定回归测试。",
        "triggers": "`/debug-it`, `debug this`, `root cause`, `perf regression`, `排查 bug`, `根因定位`",
        "en_io": "Bug symptom / perf regression → minimal repro + confirmed root-cause fix + regression test",
        "cn_io": "故障现象或性能退化 → 最小复现 + 根因修复 + 回归测试",
        "en_rules": [
            "No code edits or theory-chasing before a deterministic red-capable command runs.",
            "Tags all temporary probes `[DEBUG-<4hex>]` and verifies zero remain before closing; redacts all secrets first.",
            "Performance branch isolates the actual limiter (CPU/I/O/lock/harness) before optimizing.",
            "Completion report includes minimal repro, confirmed root-cause evidence, regression proof, and residual gaps.",
        ],
        "cn_rules": [
            "未跑出稳定红灯复现命令前禁止盲目读源码猜修复。",
            "临时探针统一打 `[DEBUG-<4hex>]` 标签并在收尾清理；所有引用输出先脱敏。",
            "性能退化分支要求先定位真实瓶颈（CPU/I/O/锁/外部依赖/测试自身）再动代码。",
            "收尾报告必须包含最小复现、已证实根因、回归测试结果与残余缺口。",
        ],
        "example": "/debug-it Checkout returns 500 when discount equals subtotal",
    },
    "verify-it": {
        "cat": "companion",
        "en_short": "Generate/maintain `verify-<app>` and write machine-readable evidence records",
        "cn_short": "生成/维护 `verify-<app>`，输出机器可读验证证据",
        "en_purpose": "Interviews the codebase to build (Mode A) and continuously audit live (Mode B) a project-local `verify-<app>` skill with isolated launch, doctor health check, real user-POV feature map, and artifact-preserving cleanup.",
        "cn_purpose": "扫描项目生成（Mode A）并长期实跑维护（Mode B）项目本地 `verify-<app>` 端到端验证技能，涵盖隔离启动、健康探针（Doctor）、用户视角特性地图与不删证据的清理流程。",
        "triggers": "`/verify-it`, `create verification skill`, `audit verify skill`, `生成验证技能`, `维护验证技能`",
        "en_io": "Repo inspection + live app run → `.claude/skills/verify-<app>/` (registered in `docs/agents/workflow.md`)",
        "cn_io": "代码库探测 + 真实拉起实测 → `.claude/skills/verify-<app>/`（并登记到 `docs/agents/workflow.md`）",
        "en_rules": [
            "Self-Proof Gate: never finishes without actually running Launch → Doctor → Drive → Cleanup on at least one feature.",
            "Writes `tasks/verification/<slug>.json` with commit identity, exact commands, outcomes, artifacts, and unverified cases.",
            "Mode B separates doc drift, harness gap, and product gap — never edits product code during maintenance.",
        ],
        "cn_rules": [
            "强制自证门禁：生成后必须实跑至少一条特征完整闭环并确认产物在清理后仍保留。",
            "写入 `tasks/verification/<slug>.json`，记录提交身份、精确命令、结果、产物与未验证项。",
            "维护模式严禁修改业务代码，明确区分文档漂移、脚本故障与真实产品缺陷。",
        ],
        "example": "/verify-it   # generate or audit verify-<app>",
    },
    "retro-it": {
        "cat": "companion",
        "en_short": "Post-session retrospective encoding guardrails at highest leverage level",
        "cn_short": "会话复盘与结构化防呆固化（架构/类型/Lint/测试优先于文档）",
        "en_purpose": "Mines recurring AI/engineering mistakes from transcripts and git history, then proposes durable fixes at the highest leverage level (Architecture → Types → Lint/CI → Behavioral Tests → Docs/Skills) while pruning stale prose.",
        "cn_purpose": "从对话记录与 git 历史中挖掘重复出现的工程失误与环境摩擦，按「架构边界 → 类型系统 → Lint/CI → 行为测试 → 文档」的最高杠杆层级提出固化方案，并清理失效冗余规则。",
        "triggers": "`/retro-it`, `retrospective`, `复盘`, `沉淀规范`, `防呆固化`",
        "en_io": "Session logs + git history + configs → approved structural guardrails + pruned `workflow.md`/rules",
        "cn_io": "会话记录 + git 历史 + 工程配置 → 经确认的防呆规则/CI 检查 + 瘦身后的规则表",
        "en_rules": [
            "Requires a mistake to recur twice (or be a high-cost failure mode) before promoting it.",
            "Proves every new lint/CI check against a real reproduction of the past mistake.",
            "Prunes stale caches and no-op rules before adding new ones; keeps `docs/agents/workflow.md` synced.",
            "Closes with an outcome report naming each accepted change, its failing-then-passing proof, and deferred follow-ups.",
        ],
        "cn_rules": [
            "同一错误出现两次以上（或高代价故障）才归类固化，拒绝为一次性意外堆砌规则。",
            "新增每条 Lint/CI 检查都必须用历史错误样本先失败、修复后通过来验证。",
            "先删除失效缓存与空操作规则再做加法，新增检查命令同步更新 `docs/agents/workflow.md`。",
            "收尾报告逐项列出已采纳变更、先失败后通过的验证证据以及延期事项。",
        ],
        "example": "/retro-it",
    },
    "walkthrough": {
        "cat": "companion",
        "en_short": "Phase-2 walkthrough with plain opening and acceptance evidence index",
        "cn_short": "Phase-2 走查报告：先说人话 + 验收证据索引 + 侧栏 HTML",
        "en_purpose": "Generates a reviewer-ready closeout document (`tasks/walkthrough-<feature>.md` + `.html`) with a jargon-free opening, provenance-labeled verification (`已实测` / `代码推断` / `未验证`), visual proof, and deploy-order prerequisites.",
        "cn_purpose": "产出面向评审者的走查交付物（`.md` + 零依赖生成的带目录侧栏 `.html`）：先说人话讲清改动前后的变化，每条验证结论标注证据来源（`已实测` / `代码推断` / `未验证`），附部署前置顺序与影响半径。",
        "triggers": "`/walkthrough`, `Phase 2 walkthrough`, `生成走查文档`",
        "en_io": "Branch diff + executed checks → `tasks/walkthrough-<feature>.md` & `.html`",
        "cn_io": "分支变更 + 实测命令输出 → `tasks/walkthrough-<feature>.md` 与 `.html`",
        "en_rules": [
            "Plain-language opening forbids code identifiers — explains user-visible before/after first.",
            "Maps every in-scope acceptance criterion to a command/artifact and provenance label; stale evidence must be rerun.",
            "Bundled `scripts/md2html.py` renders with zero third-party dependencies (and enhances via Python `markdown` if installed).",
        ],
        "cn_rules": [
            "「先说人话」段落严禁出现代码标识符，必须先用大白话讲清调用方/用户视角的改前与改后。",
            "每条验收条件都映射到命令/产物与证据来源；提交不匹配的过期证据必须重跑。",
            "内置 `scripts/md2html.py` 无需第三方库即可生成完整 HTML（若已装 `markdown` 包则自动增强）。",
        ],
        "example": "/walkthrough priority-system",
    },
    "understand": {
        "cat": "companion",
        "en_short": "Interactive diff review webpage with scope hashes and stale-snapshot detection",
        "cn_short": "带范围哈希与过期快照告警的交互式变更审阅网页",
        "en_purpose": "Scans uncommitted/branch diffs via stdlib `understand.py`, annotates each hunk with its requirement and plain-language explanation (plus optional pseudocode & call-tree panels), validates line anchors, and opens `.understand/report.html`.",
        "cn_purpose": "用纯标准库 `understand.py` 扫描工作区或分支改动，为关键代码段补充对应需求与人话解释（可选展开伪代码与调用树），校验行号锚点后打开交互式审阅网页 `.understand/report.html`。",
        "triggers": "`/understand`, `explain changes`, `解释一下新生成的代码`, `看看这次变更`",
        "en_io": "Git diff → `.understand/data.json` + `annotations.json` → `.understand/report.html`",
        "cn_io": "Git diff → `.understand/data.json` + `annotations.json` → `.understand/report.html`",
        "en_rules": [
            "Records `baseSha`, `headSha`, and `diffHash`; re-running `scan` merges annotations incrementally.",
            "`render` warns when the snapshot changed since `scan` and validates every line anchor against real hunks.",
            "Marks inferred requirements explicitly (`inferred: true`) when no PRD/Issue reference exists.",
        ],
        "cn_rules": [
            "记录 `baseSha`、`headSha` 和 `diffHash`；再次 `scan` 增量合并已有注释。",
            "`render` 在快照变化时告警，并逐条校验注释行号是否命中真实 hunk。",
            "找不到真实需求出处时标为 `inferred: true`（前端显示「推测意图」），不伪造需求。",
        ],
        "example": "/understand   # or narrow scope: python3 understand.py scan --base HEAD~1",
    },
    "code-to-spec": {
        "cat": "companion",
        "en_short": "Evidence-labeled reverse SPEC with incremental updates and defect separation",
        "cn_short": "带证据标签、增量更新与缺陷隔离的逆向规格文档",
        "en_purpose": "Reads entry points, schemas, routes, configs, and test assertions to reverse-engineer an honest SPEC (`docs/SPEC.md`) for undocumented or legacy projects without trusting stale READMEs.",
        "cn_purpose": "从入口文件、路由、Schema、配置与测试断言出发，客观逆向提炼现有项目的规格文档（`docs/SPEC.md`），不轻信过期 README，不凭空编造意图。",
        "triggers": "`/code-to-spec`, `reverse spec`, `逆向规格`, `生成规格文档`",
        "en_io": "Existing repository (Overview / Standard / Deep) → `docs/SPEC.md`",
        "cn_io": "已有代码仓库（Overview / Standard / Deep 三档深度）→ `docs/SPEC.md`",
        "en_rules": [
            "Labels claims Observed/Inferred/Unknown and records analyzed commit, baseline, and worktree state.",
            "Describes contracts and boundaries rather than pasting source implementations.",
            "Flags suspicious current behavior as a possible defect rather than codifying it as intended design.",
        ],
        "cn_rules": [
            "每条结论标注 Observed/Inferred/Unknown，并记录提交、基线和工作区状态。",
            "描述接口契约与模块边界，不在规格文档中堆砌源码实现。",
            "可疑现状标为潜在缺陷，不把现有 Bug 固化成设计规格。",
        ],
        "example": "/code-to-spec",
    },
    "smell": {
        "cat": "companion",
        "en_short": "Context-validated architecture smells, complexity & optional `--audit` trajectory",
        "cn_short": "上下文校验的架构坏味道、复杂度与可选 `--audit` 演化审计",
        "en_purpose": "Audits hotspots (or full repos) for architectural anti-patterns, Ousterhout shallow modules, complexity hotspots, observability gaps, and opt-in MISRA safety rules — plus optional `--audit` mode for recurring git-history habits, say-do gaps, and compounding churn x coupling risk.",
        "cn_purpose": "围绕高频变更热点或指定范围审计架构反模式、Ousterhout 浅模块、算法复杂度、可观测性缺口与可选 MISRA 安全规则；传入 `--audit` 时进一步结合提交历史挖掘重复坏习惯、说做落差（Say-Do Gap）及高变更×高耦合复合风险。",
        "triggers": "`/smell`, `architecture smell`, `--audit`, `架构坏味道`, `代码坏味道`, `演化审计`",
        "en_io": "Codebase / `git diff` → `tasks/smell-report-<timestamp>.md`",
        "cn_io": "代码库 / `git diff` → `tasks/smell-report-<timestamp>.md`",
        "en_rules": [
            "Applies the Deletion Test, deduplicates root causes, and prioritizes by impact/frequency/evidence/remediation cost.",
            "Separates unmeasured Big-O heuristics under `Candidates Requiring Measurement` (excluded from severity totals).",
            "`--audit` loads `references/audit-trajectory.md` to audit git habits, say-do gaps, and 6-month churn x coupling risk with strict `file:line` + `commit SHA` evidence.",
        ],
        "cn_rules": [
            "用「删除测试」去重根因，并按影响、频率、证据与修复成本排序优先级。",
            "未经过实测/Profile 的静态复杂度信号单列为「待测量候选项」，不计入严重级别总数。",
            "`--audit` 加载 `references/audit-trajectory.md`，只评代码与演进轨迹不评人，强制每条带 `file:line` + `commit SHA` 实证。",
        ],
        "example": "/smell   # or: /smell --audit",
    },
    "refactor": {
        "cat": "companion",
        "en_short": "Small-step refactoring with baseline behavior contract and before/after proof",
        "cn_short": "小步重构：基线行为契约 + 前后对照验证",
        "en_purpose": "Guides surgical, behavior-preserving refactoring: writes characterization tests first if absent, checks counter-pressures against speculative OCP/DIP layers, and steps one small verified commit at a time.",
        "cn_purpose": "指导保持外部行为不变的手术式重构：无测试先补特征测试，动刀前用反过度抽象清单排查伪 DRY 与单实现接口，随后按「单步改动 → 编译 → 测试 → 提交」小步推进。",
        "triggers": "`/refactor`, `重构`, `clean up`, `simplify`",
        "en_io": "Target module + characterization tests → small verified `refactor:` commits",
        "cn_io": "目标模块 + 特征测试基线 → 逐步验证的小粒度 `refactor:` 提交",
        "en_rules": [
            "Refuses behavior changes; any observable difference stops the refactor and moves to `implement-it`.",
            "Captures the behavior contract before editing and compares baseline vs post-step evidence.",
            "Checks counter-pressures against speculative abstractions and preserves errors/ordering/cleanup semantics.",
        ],
        "cn_rules": [
            "严禁改变外部行为；一旦观察到差异立即停止重构并转交 `implement-it`。",
            "动工前记录行为契约，并在每一步比较基线与重构后的证据。",
            "反查过度抽象，同时保留错误码、顺序、事务与清理语义。",
        ],
        "example": "/refactor src/orders/pricing.ts",
    },
    "superman": {
        "cat": "companion",
        "en_short": "Superman mode: five extreme engineering mandates",
        "cn_short": "超人模式：5 条极限工程指令",
        "en_purpose": "Superman mode packages five extreme engineering mandates into one on-demand skill: 100x performance, delete half the code with no feature loss, find every edge case and logic flaw, re-examine the whole architecture with unlimited time, and re-polish the project to top-engineer standards. Use it for focused overhaul sprints or deliberate above-baseline polish; the skill contains only these five rules.",
        "cn_purpose": "超人模式把 5 条极限工程指令打包成一个按需调用的技能：性能提升 100 倍、删掉一半代码同时保留全部功能、找出所有边界条件与逻辑漏洞、假设无限时间重新审视整个技术方案、以顶级工程师标准重新打磨项目。适合集中攻坚或刻意做一次超越日常标准的全面打磨；技能本身只包含这 5 条规则。",
        "triggers": "`/superman`, `superman`, `超人模式`, `超人`",
        "en_io": "Target codebase → extreme optimization, deletion, audit, redesign, and polish",
        "cn_io": "目标代码库 → 极限优化、删减、审计、重审与打磨",
        "en_rules": [
            "Push performance by 100x on project-related code.",
            "Cut the code in half while keeping every feature.",
            "Surface all potential edge cases and logic flaws.",
            "Re-examine the whole technical approach assuming unlimited time.",
            "Re-polish the project to the standard of a top engineer.",
        ],
        "cn_rules": [
            "把本项目相关代码的性能提升 100 倍。",
            "删掉一半代码，同时保留所有功能。",
            "找出所有潜在的边界条件和逻辑漏洞。",
            "假设你有无限时间，重新审视本项目整个技术方案。",
            "以顶级工程师的标准，把本项目相关项目重新打磨一遍。",
        ],
        "example": "/superman",
    },
}

SKILL_MODES: list[dict[str, object]] = [
    {
        "id": "prd-strict",
        "command": "/prd --strict",
        "base": "prd",
        "ref_path": "skills/prd/references/formal-spec.md",
        "en_short": "Formal 5-pattern EARS + Design-by-Contract (`Preconditions` / `Postconditions` / `Invariants`)",
        "cn_short": "形式化 5 种 EARS 句式 + 契约式设计（前置 / 后置 / 不变式）",
        "en_when": "Safety-critical, financial, concurrency, or compliance-sensitive requirements where natural language invites ambiguity.",
        "cn_when": "涉及资金、并发、安全关键路径或高可靠要求，需要消除自然语言歧义时。",
        "en_purpose": "Loads `references/formal-spec.md` so every `FR-N` uses one strict EARS sentence pattern (`Ubiquitous`, `Event-driven`, `State-driven`, `Unwanted behavior`, or `Complex`) paired with checkable Preconditions, Postconditions, and Invariants.",
        "cn_purpose": "按需加载 `references/formal-spec.md`，强制每条 `FR-N` 使用 5 种标准 EARS 句式之一，并附上可断言校验的前置条件、后置条件与系统不变式。",
        "en_bullets": [
            "Replaces vague prose like `valid input` or `handled properly` with checkable assertions.",
            "Forces explicit contract behavior when preconditions are unmet (reject with error code vs. undefined).",
            "Pairs directly with `/review-it --strict` when end-to-end auditability is needed.",
        ],
        "cn_bullets": [
            "禁用「合法输入」「妥善处理」等模糊措辞，每个契约条款都必须可写成断言。",
            "强制声明前置条件不满足时的明确行为（如返回具体错误码拒绝）。",
            "可与下游 `/review-it --strict` 形成完整的形式化需求到验证闭环。",
        ],
        "example": "/prd --strict Payment webhook idempotency",
    },
    *[
        {
            "id": f"{base}-lite", "command": f"/{base} --lite", "base": base,
            "ref_path": f"skills/{base}/SKILL.md",
            "en_short": "Goal, boundaries and observable acceptance criteria",
            "cn_short": "只写目标、边界和可观察的验收标准",
            "en_when": "A small, reversible change with clear acceptance.",
            "cn_when": "边界清晰且易回退的小改动。",
            "en_purpose": "Skip the full interview and template. Preserve acceptance IDs.",
            "cn_purpose": "省去完整访谈和模板，保留验收 ID。",
            "en_bullets": ["Strict mode takes precedence. Include the public test seam in a Lite SPEC."],
            "cn_bullets": ["严格模式优先。轻量 SPEC 需注明可测试的公开接口。"],
            "example": f"/{base} --lite Export filtered rows",
        } for base in ("prd", "spec")
    ],
    *[
        {
            "id": f"{base}-{flag}", "command": f"/{base} --{flag}", "base": base,
            "ref_path": f"skills/{base}/SKILL.md",
            "en_short": "Push and open one batch PR/MR" if flag == "pr" else "Deliver one reviewed batch through merge",
            "cn_short": "推送并创建一个批次 PR/MR" if flag == "pr" else "整批评审通过后统一交付到合并为止",
            "en_when": "Once all required work is integrated and reviewed.",
            "cn_when": "全部必需任务集成并通过评审后。",
            "en_purpose": "By default stop on one integration branch. `--pr` pushes and opens or reuses one PR/MR. `--ship` also merges after checks. Local supports merge only.",
            "cn_purpose": "默认停在同一条集成分支。`--pr` 推送并创建或复用一个 PR/MR，`--ship` 在检查通过后继续合并。Local 仅支持本地合并。",
            "en_bullets": ["Comments, closure and branch deletion need separate permission."],
            "cn_bullets": ["评论、关单和删除分支分别授权。"],
            "example": f"/{base} --{flag}",
        } for base in ("loop-it", "graph") for flag in ("pr", "ship")
    ],
    {
        "id": "review-adversarial",
        "command": "/review-it --adversarial",
        "base": "review-it",
        "ref_path": "skills/review-it/SKILL.md",
        "en_short": "Adversarial Proof-by-Run using repro scripts and property-based/fuzz probes",
        "cn_short": "实证对抗审查：用复现脚本与性质/模糊测试探针直接击穿实现",
        "en_when": "High-risk diffs, tricky edge cases, state machines, parsers, or AI-written changes you want stress-tested beyond static reading.",
        "cn_when": "高风险改动、复杂边界、状态机/编解码逻辑，或想对 AI 生成代码做超越静态阅读的真刀实枪压力测试时。",
        "en_purpose": "Dispatches fresh adversary subagent(s) briefed to break the change and prove every finding with an executed test, repro script, or command output. Against contract invariants, prefers temporary property-based or fuzz probes to shrink minimal counterexamples before converting confirmed bugs into deterministic regression tests.",
        "cn_purpose": "派驻新鲜对抗子 Agent 专职「挑刺破防」：任何缺陷必须以实际跑通的测试、复现脚本或命令输出为证；针对契约不变量优先用临时性质/模糊测试探针压出最小反例，修复时再沉淀为快速确定性的回归单测。",
        "en_bullets": [
            "Re-runs every claimed repro in the main review flow and drops all unproven speculation.",
            "Avoids adding new repo dependencies or slow/flaky PBT suites unless the project already uses one.",
        ],
        "cn_bullets": [
            "所有对抗报告的复现都由评审主流程复核，无实证的空想猜测全部丢弃。",
            "临时探针跑完即清理，不引入多余仓库依赖，只保留收缩后的最小确定性反例回归测试。",
        ],
        "example": "/review-it --adversarial",
    },
    {
        "id": "review-strict",
        "command": "/review-it --strict",
        "base": "review-it",
        "ref_path": "skills/review-it/references/formal-gate.md",
        "en_short": "Strict formal acceptance gate with bidirectional traceability and risk log",
        "cn_short": "严格形式化验收门禁：双向追溯矩阵、证据等级与遗留风险台账",
        "en_when": "Safety-critical, regulated, or `--strict` PRD changes requiring full auditability across requirements, code, and proofs.",
        "cn_when": "安全关键、合规审计或配合 `/prd --strict` 的高可靠交付，需要逐条对齐需求、代码与验证证据时。",
        "en_purpose": "Loads `references/formal-gate.md` to attach a bidirectional `Requirement <-> Code <-> Verification` traceability matrix, deterministic/executable proof verdicts, a problem report disposition log, and an explicit residual risk register.",
        "cn_purpose": "加载 `references/formal-gate.md`，输出双向可追溯矩阵（`Requirement <-> Code <-> Verification`）、确定性工具/可执行实证结论、缺陷处置记录以及遗留风险登记表。",
        "en_bullets": [
            "Flags both `unimplemented`/`unverified` requirements (forward) and `orphan`/`untested` changes (backward).",
            "Blocks sign-off unless every finding is explicitly dispositioned (`corrected`, `deferred`, or `rejected` with reason).",
        ],
        "cn_bullets": [
            "前向排查漏做/漏测需求，反向排查无需求来源的孤儿改动与未覆盖逻辑。",
            "每条评审发现都必须明确处置状态，未闭环前不予给出验收通过结论。",
        ],
        "example": "/review-it --strict",
    },
    {
        "id": "smell-audit",
        "command": "/smell --audit",
        "base": "smell",
        "ref_path": "skills/smell/references/audit-trajectory.md",
        "en_short": "Trajectory & Say-Do Gap audit: git habits, broken promises, and 6-month churn x coupling risk",
        "cn_short": "演化轨迹与言行落差审计：Git 惯性坏习惯、说做不符与 6 个月腐化推演",
        "en_when": "Onboarding onto a legacy repo, auditing long-lived AI-assisted codebases, or checking whether stated refactors/ADRs match commit reality.",
        "cn_when": "接手遗留仓库、定期体检长期 AI 协作项目，或核查宣称的重构计划/ADR 是否真正落地时。",
        "en_purpose": "Loads `references/audit-trajectory.md` to evaluate three history-backed dimensions while critiquing code and commit trajectory rather than people: recurring degradation habits across 2+ commits, Say-Do gaps between docs/refactor commits and real diffs, and top 2–3 6-month compounding risk points (`measured churn x structural coupling`).",
        "cn_purpose": "加载 `references/audit-trajectory.md`，围绕提交历史展开三项深度审计（只评代码与演进轨迹不评人，严禁空口夸大）：跨 2+ 次提交重复出现的退化习惯、文档/ADR/重构提交与真实代码的落差（Say-Do Gap），以及高变更×高耦合下的未来 6 个月复合腐化风险点。",
        "en_bullets": [
            "Enforces a hard evidence gate: every claim must cite concrete `file:line` references plus `commit SHA`s or measured churn.",
            "Routes structural cleanup to `/refactor` and recurring habit guardrails to `/retro-it`.",
        ],
        "cn_bullets": [
            "强制硬证据门槛：每条结论必须同时给出 `file:line` 与 `commit SHA` / 实测 churn 数据。",
            "将可重构的结构病灶路由给 `/refactor`，把反复踩坑的开发惯性路由给 `/retro-it` 固化为防呆规则。",
        ],
        "example": "/smell --audit",
    },
    {
        "id": "verify-modes",
        "command": "/verify-it (Mode A / Mode B)",
        "base": "verify-it",
        "ref_path": "skills/verify-it/SKILL.md",
        "en_short": "Mode A (Generate `verify-<app>`) vs. Mode B (Maintain & audit live against source)",
        "cn_short": "双模式切换：Mode A（首次生成 `verify-<app>`）与 Mode B（实测巡检防漂移）",
        "en_when": "Mode A when a repo lacks a project-local `verify-*` skill; Mode B after features ship or when verification scripts drift from current code.",
        "cn_when": "仓库尚未建立端到端验证脚手架时自动走 Mode A；已有 `verify-*` 技能且功能演进后跑 Mode B 巡检防漂移。",
        "en_purpose": "Automatically selects Mode A (interview the repo and generate a tested `verify-<app>` skill + user-POV `features/` map) or Mode B (verify every feature file against source and drive every feature live to eliminate stale steps).",
        "cn_purpose": "自动识别项目状态：无验证技能时执行 Mode A，探测服务/页面/CLI 入口并生成带用户视角特性地图的 `verify-<app>`；已存在时执行 Mode B，对照源码并真跑全量特性以消除脚本与现实漂移。",
        "en_bullets": [
            "Auto-detects `.claude/skills/`, `.agents/skills/`, or `.cursor/skills/` as the target skill directory.",
            "Produces live proof artifacts that `/walkthrough` and `/ship-it` cite directly.",
        ],
        "cn_bullets": [
            "自动探测 `.claude/skills/`、`.agents/skills/` 或 `.cursor/skills/` 作为落盘目录。",
            "真实驱动与截图/输出产物可直接作为 `/walkthrough` 和 `/ship-it` 的一级实证。",
        ],
        "example": "/verify-it   # auto-selects Mode A (Generate) or Mode B (Maintain)",
    },
    {
        "id": "understand-flags",
        "command": "/understand --base / --out / --reset",
        "base": "understand",
        "ref_path": "skills/understand/SKILL.md",
        "en_short": "Override diff base (`--base`), output directory (`--out`), or discard cached annotations (`--reset`)",
        "cn_short": "自定义对比基准（`--base`）、产物目录（`--out`）或重置缓存标注（`--reset`）",
        "en_when": "Reviewing a stacked branch against a non-default base, exporting HTML outside `.understand/`, or forcing a fresh explanation pass.",
        "cn_when": "需要对比特定分支/提交（而非默认主干 merge-base）、更换 HTML 输出目录，或清空旧注解重来时。",
        "en_bullets": [
            "`--base <ref>`: override the default merge-base diff target against `main`/`master`.",
            "`--out <dir>` and `--reset`: redirect generated assets away from `.understand/` or drop prior annotations before re-explaining.",
        ],
        "en_purpose": "Passes optional flags directly to `skills/understand/scripts/understand.py` so stacked branches, multi-commit reviews, and clean re-scans work without editing scripts.",
        "cn_purpose": "透传参数给 `skills/understand/scripts/understand.py`，支持在不改脚本的情况下精准控制 diff 范围、导出路径与增量注解状态。",
        "cn_bullets": [
            "`--base <ref>`：指定对比基准分支或提交，适配特性分支套分支（stacked branch）场景。",
            "`--out <dir>` 与 `--reset`：将审阅网页输出到指定目录，或丢弃历史标注重新生成解释。",
        ],
        "example": "/understand --base origin/release --reset",
    },
]


def load_canonical_skills() -> list[str]:
    data = json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))
    skills = []
    for entry in data.get("skills", []):
        if not entry.startswith("./skills/"):
            raise ValueError(f"Unexpected plugin.json skill entry: {entry}")
        skills.append(entry[len("./skills/") :])
    if set(skills) != set(SKILL_DOCS):
        missing = sorted(set(skills) - set(SKILL_DOCS))
        extra = sorted(set(SKILL_DOCS) - set(skills))
        raise ValueError(f"SKILL_DOCS mismatch: missing={missing}, extra={extra}")
    return skills


def parse_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        raise ValueError(f"Missing YAML frontmatter in {path}")
    fields: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        km = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if km:
            val = km.group(2).strip()
            if (val.startswith('"') and val.endswith('"')) or (
                val.startswith("'") and val.endswith("'")
            ):
                val = val[1:-1]
            fields[km.group(1)] = val
    return fields


def render_inline_md(text: str) -> str:
    """Escape HTML, then render `code` and **bold** spans cleanly."""
    escaped = html.escape(text)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    return escaped


def render_readme_tables(skills: list[str], lang: str) -> str:
    core = [s for s in skills if SKILL_DOCS[s]["cat"] == "core"]
    comp = [s for s in skills if SKILL_DOCS[s]["cat"] == "companion"]
    key = "en_short" if lang == "en" else "cn_short"
    if lang == "en":
        lines = [
            "### Core Delivery Spine",
            "",
            "| Command | Description |",
            "|---------|-------------|",
        ]
        for s in core:
            lines.append(f"| [`/{s}`](./skills/{s}/SKILL.md) | {SKILL_DOCS[s][key]} |")
        lines += [
            "",
            "### Engineering Companions",
            "",
            "| Command | Description |",
            "|---------|-------------|",
        ]
        for s in comp:
            lines.append(f"| [`/{s}`](./skills/{s}/SKILL.md) | {SKILL_DOCS[s][key]} |")
        mode_key = "en_short" if lang == "en" else "cn_short"
        lines += [
            "",
            "### Optional Skill Modes",
            "",
            "| Mode | Base Skill | When to Use & What It Adds |",
            "|------|------------|----------------------------|",
        ]
        for m in SKILL_MODES:
            lines.append(
                f"| [`{m['command']}`](./{m['ref_path']}) | [`/{m['base']}`](./skills/{m['base']}/SKILL.md) | {m[mode_key]} |"
            )
    else:
        lines = [
            "### 核心交付主链",
            "",
            "| 命令 | 说明 |",
            "|------|------|",
        ]
        for s in core:
            lines.append(f"| [`/{s}`](./skills/{s}/SKILL.md) | {SKILL_DOCS[s][key]} |")
        lines += [
            "",
            "### 工程配套技能",
            "",
            "| 命令 | 说明 |",
            "|------|------|",
        ]
        for s in comp:
            lines.append(f"| [`/{s}`](./skills/{s}/SKILL.md) | {SKILL_DOCS[s][key]} |")
        mode_key = "en_short" if lang == "en" else "cn_short"
        lines += [
            "",
            "### 技能可选模式",
            "",
            "| 模式 / 参数 | 所属技能 | 适用场景与增强能力 |",
            "|-------------|----------|--------------------|",
        ]
        for m in SKILL_MODES:
            lines.append(
                f"| [`{m['command']}`](./{m['ref_path']}) | [`/{m['base']}`](./skills/{m['base']}/SKILL.md) | {m[mode_key]} |"
            )
    return "\n".join(lines)


def replace_marker_block(path: Path, body: str) -> str:
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(r"<!-- SKILLS:START -->.*?<!-- SKILLS:END -->", re.DOTALL)
    if not pattern.search(text):
        raise ValueError(f"Missing SKILLS markers in {path}")
    replacement = f"<!-- SKILLS:START -->\n{body}\n<!-- SKILLS:END -->"
    return pattern.sub(lambda _: replacement, text, count=1)


def _workflow_svg(is_cn: bool, standalone: bool = False) -> str:
    if is_cn:
        t = {
            "s1": "1 初始化",
            "s2": "2 规划拆解",
            "s3": "3 实现执行",
            "s4": "4 评审交付",
            "s5": "按需配套",
            "setup_sub": "一次初始化 · 生成 docs/agents/workflow.md",
            "prd_sub": "决策树追问",
            "spec_sub": "可选 · 契约 + 取舍",
            "issues_sub": "垂直切片 + 硬/软依赖",
            "impl_sub": "单任务 TDD + 接缝",
            "loop_sub": "串行 → 集成支路",
            "graph_sub": "并发 → 波次评审",
            "or": "或",
            "rev_sub": "快照绑定独立双轴评审",
            "ship_sub": "分阶段授权交付",
            "comp_hdr": "按需调用，不绑死主链（随时介入排障、验证、复盘与重构）",
            "comp_r1": "日常配套： /debug-it  ·  /verify-it  ·  /retro-it  ·  /walkthrough",
            "comp_r2": "审阅与重构： /understand  ·  /code-to-spec  ·  /smell  ·  /refactor  ·  /superman",
        }
    else:
        t = {
            "s1": "1 Setup",
            "s2": "2 Plan & Slice",
            "s3": "3 Execute",
            "s4": "4 Review & Ship",
            "s5": "Companions",
            "setup_sub": "One-time setup · writes docs/agents/workflow.md",
            "prd_sub": "Frontier grilling",
            "spec_sub": "Optional · Seams + Rationale",
            "issues_sub": "Vertical slices + hard/soft edges",
            "impl_sub": "Single-issue TDD + seams",
            "loop_sub": "Serial -> integration",
            "graph_sub": "Parallel -> wave review",
            "or": "OR",
            "rev_sub": "Snapshot-bound two-axis review",
            "ship_sub": "Stage-gated delivery",
            "comp_hdr": "On-demand companions (never block the core delivery chain)",
            "comp_r1": "Daily: /debug-it  ·  /verify-it  ·  /retro-it  ·  /walkthrough",
            "comp_r2": "Insight & health: /understand  ·  /code-to-spec  ·  /smell  ·  /refactor  ·  /superman",
        }

    size_attrs = ' width="920" height="520"' if standalone else ""
    bg_rect = (
        '\n  <rect x="0.5" y="0.5" width="919" height="519" rx="16" fill="#FAF9F6" stroke="#E8E4DE"/>'
        if standalone
        else ""
    )
    xml_hdr = '<?xml version="1.0" encoding="UTF-8"?>\n' if standalone else ""

    return f"""{xml_hdr}<svg viewBox="0 0 920 520"{size_attrs} xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Goal Workflow 5-Tier Pipeline" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', sans-serif">{bg_rect}
  <defs>
    <marker id="wf-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#8A847C"/>
    </marker>
  </defs>

  <!-- Left tier badges -->
  <rect x="20" y="34" width="98" height="36" rx="8" fill="#F3F1EA" stroke="#E0DBD3"/>
  <text x="69" y="56" text-anchor="middle" font-size="12" font-weight="600" fill="#5C5A56">{html.escape(t['s1'])}</text>

  <rect x="20" y="127" width="98" height="36" rx="8" fill="#F3F1EA" stroke="#E0DBD3"/>
  <text x="69" y="149" text-anchor="middle" font-size="12" font-weight="600" fill="#5C5A56">{html.escape(t['s2'])}</text>

  <rect x="20" y="221" width="98" height="36" rx="8" fill="#FDF5F1" stroke="#E9C7BA"/>
  <text x="69" y="243" text-anchor="middle" font-size="12" font-weight="600" fill="#A44D2F">{html.escape(t['s3'])}</text>

  <rect x="20" y="315" width="98" height="36" rx="8" fill="#EEF5F0" stroke="#C6DFCE"/>
  <text x="69" y="337" text-anchor="middle" font-size="12" font-weight="600" fill="#2F6F4E">{html.escape(t['s4'])}</text>

  <rect x="20" y="431" width="98" height="36" rx="8" fill="#F6F4EE" stroke="#E0DBD3"/>
  <text x="69" y="453" text-anchor="middle" font-size="12" font-weight="600" fill="#6E6A64">{html.escape(t['s5'])}</text>

  <!-- Tier 1: Setup -->
  <rect x="308" y="20" width="420" height="64" rx="10" fill="#F3F1EA" stroke="#D97757" stroke-width="1.6"/>
  <text x="518" y="46" text-anchor="middle" font-size="14" font-weight="700" fill="#1F1E1D">/goal-workflow-setup · /goal</text>
  <text x="518" y="67" text-anchor="middle" font-size="12" fill="#6E6A64">{html.escape(t['setup_sub'])}</text>

  <line x1="518" y1="84" x2="518" y2="108" stroke="#8A847C" stroke-width="1.6" marker-end="url(#wf-arr)"/>

  <!-- Tier 2: Plan & Slice -->
  <rect x="136" y="112" width="220" height="66" rx="10" fill="#FFFFFF" stroke="#D8D2C8" stroke-width="1.4"/>
  <text x="246" y="139" text-anchor="middle" font-size="14" font-weight="700" fill="#1F1E1D">/prd</text>
  <text x="246" y="160" text-anchor="middle" font-size="12" fill="#6E6A64">{html.escape(t['prd_sub'])}</text>

  <line x1="356" y1="145" x2="395" y2="145" stroke="#8A847C" stroke-width="1.5" marker-end="url(#wf-arr)"/>

  <rect x="400" y="112" width="236" height="66" rx="10" fill="#FFFFFF" stroke="#D8D2C8" stroke-width="1.4" stroke-dasharray="5 4"/>
  <text x="518" y="139" text-anchor="middle" font-size="14" font-weight="700" fill="#1F1E1D">/spec</text>
  <text x="518" y="160" text-anchor="middle" font-size="12" fill="#6E6A64">{html.escape(t['spec_sub'])}</text>

  <line x1="636" y1="145" x2="675" y2="145" stroke="#8A847C" stroke-width="1.5" marker-end="url(#wf-arr)"/>

  <rect x="680" y="112" width="220" height="66" rx="10" fill="#FFFFFF" stroke="#D8D2C8" stroke-width="1.4"/>
  <text x="790" y="139" text-anchor="middle" font-size="14" font-weight="700" fill="#1F1E1D">/to-issues</text>
  <text x="790" y="160" text-anchor="middle" font-size="12" fill="#6E6A64">{html.escape(t['issues_sub'])}</text>

  <line x1="518" y1="178" x2="518" y2="202" stroke="#8A847C" stroke-width="1.6" marker-end="url(#wf-arr)"/>

  <!-- Tier 3: Execute (choose 1 of 3) -->
  <rect x="136" y="206" width="220" height="66" rx="10" fill="#FDF5F1" stroke="#D97757" stroke-width="1.5"/>
  <text x="246" y="233" text-anchor="middle" font-size="14" font-weight="700" fill="#1F1E1D">/implement-it</text>
  <text x="246" y="254" text-anchor="middle" font-size="12" fill="#6E6A64">{html.escape(t['impl_sub'])}</text>

  <rect x="364" y="227" width="28" height="24" rx="12" fill="#F3F1EA" stroke="#E0DBD3"/>
  <text x="378" y="243" text-anchor="middle" font-size="11" font-weight="600" fill="#7C7770">{html.escape(t['or'])}</text>

  <rect x="400" y="206" width="236" height="66" rx="10" fill="#FDF5F1" stroke="#D97757" stroke-width="1.5"/>
  <text x="518" y="233" text-anchor="middle" font-size="14" font-weight="700" fill="#1F1E1D">/loop-it</text>
  <text x="518" y="254" text-anchor="middle" font-size="12" fill="#6E6A64">{html.escape(t['loop_sub'])}</text>

  <rect x="644" y="227" width="28" height="24" rx="12" fill="#F3F1EA" stroke="#E0DBD3"/>
  <text x="658" y="243" text-anchor="middle" font-size="11" font-weight="600" fill="#7C7770">{html.escape(t['or'])}</text>

  <rect x="680" y="206" width="220" height="66" rx="10" fill="#FDF5F1" stroke="#D97757" stroke-width="1.5"/>
  <text x="790" y="233" text-anchor="middle" font-size="14" font-weight="700" fill="#1F1E1D">/graph</text>
  <text x="790" y="254" text-anchor="middle" font-size="12" fill="#6E6A64">{html.escape(t['graph_sub'])}</text>

  <line x1="518" y1="272" x2="518" y2="296" stroke="#8A847C" stroke-width="1.6" marker-end="url(#wf-arr)"/>

  <!-- Tier 4: Review & Ship -->
  <rect x="176" y="300" width="310" height="66" rx="10" fill="#EEF5F0" stroke="#3D7A5A" stroke-width="1.5"/>
  <text x="331" y="327" text-anchor="middle" font-size="14" font-weight="700" fill="#1F1E1D">/review-it</text>
  <text x="331" y="348" text-anchor="middle" font-size="12" fill="#2F6F4E">{html.escape(t['rev_sub'])}</text>

  <line x1="486" y1="333" x2="545" y2="333" stroke="#8A847C" stroke-width="1.5" marker-end="url(#wf-arr)"/>

  <rect x="550" y="300" width="310" height="66" rx="10" fill="#EEF3FA" stroke="#2B6CB0" stroke-width="1.5"/>
  <text x="705" y="327" text-anchor="middle" font-size="14" font-weight="700" fill="#1F1E1D">/ship-it</text>
  <text x="705" y="348" text-anchor="middle" font-size="12" fill="#2B6CB0">{html.escape(t['ship_sub'])}</text>

  <line x1="518" y1="366" x2="518" y2="393" stroke="#8A847C" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#wf-arr)"/>

  <!-- Tier 5: On-demand Companions -->
  <rect x="136" y="398" width="764" height="102" rx="12" fill="#F6F4EE" stroke="#E0DBD3" stroke-width="1.3"/>
  <text x="518" y="421" text-anchor="middle" font-size="12" font-weight="600" fill="#6E6A64">{html.escape(t['comp_hdr'])}</text>
  <text x="518" y="451" text-anchor="middle" font-size="13" font-weight="600" fill="#1F1E1D">{html.escape(t['comp_r1'])}</text>
  <text x="518" y="480" text-anchor="middle" font-size="12.5" font-weight="500" fill="#5C5A56">{html.escape(t['comp_r2'])}</text>
</svg>"""


def _render_skill_block(name: str, is_cn: bool) -> str:
    d = SKILL_DOCS[name]
    short = d["cn_short"] if is_cn else d["en_short"]
    purpose = d["cn_purpose"] if is_cn else d["en_purpose"]
    io = d["cn_io"] if is_cn else d["en_io"]
    rules = d["cn_rules"] if is_cn else d["en_rules"]
    triggers = str(d["triggers"])
    example = str(d["example"])

    lbl_triggers = "触发方式：" if is_cn else "Triggers:"
    lbl_io = "输入与产出：" if is_cn else "Inputs & Output:"
    lbl_rules = "关键约束" if is_cn else "Key Rules"
    lbl_src = "查看源码" if is_cn else "View SKILL.md"
    rules_li = "\n".join(f"          <li>{render_inline_md(str(r))}</li>" for r in rules)

    return f"""      <article class="skill-doc" id="skill-{html.escape(name)}">
        <div class="skill-head">
          <div>
            <h3><code>/{html.escape(name)}</code> — {render_inline_md(str(short))}</h3>
          </div>
          <a class="src-link" href="{GITHUB_BLOB_BASE}/{html.escape(name)}/SKILL.md" target="_blank" rel="noopener">{lbl_src} ↗</a>
        </div>
        <p>{render_inline_md(str(purpose))}</p>
        <div class="meta-grid">
          <div><span class="meta-k">{lbl_triggers}</span> {render_inline_md(triggers)}</div>
          <div><span class="meta-k">{lbl_io}</span> {render_inline_md(str(io))}</div>
        </div>
        <h4>{lbl_rules}</h4>
        <ul>
{rules_li}
        </ul>
        <pre><code>{html.escape(example)}</code></pre>
      </article>"""


def _render_mode_block(mode: dict[str, object], is_cn: bool) -> str:
    mid = str(mode["id"])
    command = str(mode["command"])
    base = str(mode["base"])
    ref_path = str(mode["ref_path"])
    rel_skills_path = ref_path[len("skills/") :] if ref_path.startswith("skills/") else ref_path
    short = mode["cn_short"] if is_cn else mode["en_short"]
    when = mode["cn_when"] if is_cn else mode["en_when"]
    purpose = mode["cn_purpose"] if is_cn else mode["en_purpose"]
    bullets = mode["cn_bullets"] if is_cn else mode["en_bullets"]
    example = str(mode["example"])

    lbl_base = "所属技能：" if is_cn else "Base Skill:"
    lbl_when = "适用场景：" if is_cn else "When to Use:"
    lbl_adds = "增强能力" if is_cn else "What It Adds"
    lbl_src = "查看规范" if is_cn else "View Source"
    bullets_li = "\n".join(f"          <li>{render_inline_md(str(b))}</li>" for b in bullets)

    return f"""      <article class="skill-doc" id="mode-{html.escape(mid)}">
        <div class="skill-head">
          <div>
            <h3><code>{html.escape(command)}</code> — {render_inline_md(str(short))}</h3>
          </div>
          <a class="src-link" href="{GITHUB_BLOB_BASE}/{html.escape(rel_skills_path)}" target="_blank" rel="noopener">{lbl_src} ↗</a>
        </div>
        <p>{render_inline_md(str(purpose))}</p>
        <div class="meta-grid">
          <div><span class="meta-k">{lbl_base}</span> <a href="#skill-{html.escape(base)}"><code>/{html.escape(base)}</code></a></div>
          <div><span class="meta-k">{lbl_when}</span> {render_inline_md(str(when))}</div>
        </div>
        <h4>{lbl_adds}</h4>
        <ul>
{bullets_li}
        </ul>
        <pre><code>{html.escape(example)}</code></pre>
      </article>"""


def render_html_doc(skills: list[str], fm_map: dict[str, dict[str, str]], lang: str) -> str:
    is_cn = lang == "cn"
    core = [s for s in skills if SKILL_DOCS[s]["cat"] == "core"]
    comp = [s for s in skills if SKILL_DOCS[s]["cat"] == "companion"]

    title = (
        "Goal Workflow 使用指南 — AI 研发工作流"
        if is_cn
        else "Goal Workflow Guide — AI Software Engineering Workflow"
    )
    quickstart = ("⚡ 5 分钟快速上手 · Matt's / pstack 迁移指南 →" if is_cn
                  else "⚡ 5-minute Quickstart · Matt's / pstack migration guide →")
    subtitle = (
        f"{len(skills)} 个精简高信噪比技能：以仓库契约为唯一事实源，串联需求深挖、设计取舍、垂直切片、TDD 实现、独立双轴评审与规范交付。"
        if is_cn
        else f"{len(skills)} lean, high-signal skills grounded in a single repo contract — connecting discovery, design rationale, vertical slicing, TDD, independent review, and shipping."
    )
    switch_href = "index_en.html" if is_cn else "index_cn.html"
    switch_label = "English" if is_cn else "简体中文"

    toc_core_links = "\n".join(
        f'          <li><a href="#skill-{html.escape(s)}">/{html.escape(s)}</a></li>'
        for s in core
    )
    toc_comp_links = "\n".join(
        f'          <li><a href="#skill-{html.escape(s)}">/{html.escape(s)}</a></li>'
        for s in comp
    )
    toc_mode_links = "\n".join(
        f'          <li><a href="#mode-{html.escape(str(m["id"]))}">{html.escape(str(m["command"]))}</a></li>'
        for m in SKILL_MODES
    )

    core_blocks = "\n".join(_render_skill_block(s, is_cn) for s in core)
    comp_blocks = "\n".join(_render_skill_block(s, is_cn) for s in comp)
    mode_blocks = "\n".join(_render_mode_block(m, is_cn) for m in SKILL_MODES)
    mode_count = len(SKILL_MODES)

    if is_cn:
        toc_sections = f"""        <li class="toc-group"><a href="#overview">1. 设计理念与核心原则</a></li>
        <li class="toc-group"><a href="#install">2. 安装与仓库初始化</a></li>
        <li class="toc-group"><a href="#workflow">3. 端到端工作流与路径选择</a></li>
        <li class="toc-group"><a href="#core-spine">4. 核心交付主链 ({len(core)})</a>
          <ol>
{toc_core_links}
          </ol>
        </li>
        <li class="toc-group"><a href="#companions">5. 工程配套技能 ({len(comp)})</a>
          <ol>
{toc_comp_links}
          </ol>
        </li>
        <li class="toc-group"><a href="#skill-modes">6. 技能可选模式详解 ({mode_count})</a>
          <ol>
{toc_mode_links}
          </ol>
        </li>
        <li class="toc-group"><a href="#scenarios">7. 典型实战场景</a></li>
        <li class="toc-group"><a href="#comparison">8. 与 Matt's Skills / pstack 对比</a></li>
        <li class="toc-group"><a href="#faq">9. 常见问题 (FAQ)</a></li>"""

        body_sections = f"""    <section id="overview">
      <h2>1. 设计理念与核心原则</h2>
      <p><strong>Goal Workflow</strong> 是一套可直接装进 Claude Code、Codex、OpenCode、Antigravity CLI 等 AI 编码工具的研发技能集。整个仓库严格遵守四条工程原则：</p>
      <div class="pillars">
        <div class="pillar">
          <h4>单文件不超过 160 行</h4>
          <p>所有 <code>SKILL.md</code> 主体均控制在 160 行以内；重型参考模板、状态机或目录全部下沉到 <code>references/</code> 按需加载，避免稀释模型注意力。</p>
        </div>
        <div class="pillar">
          <h4>单一仓库契约</h4>
          <p><code>/goal-workflow-setup</code> 一次生成 <code>docs/agents/workflow.md</code>，统一托管平台、默认分支与测试命令，下游所有技能直接复用。</p>
        </div>
        <div class="pillar">
          <h4>强制独立评审</h4>
          <p>实现上下文禁止自审放行；<code>/review-it</code> 在新鲜独立上下文中并行运行规范检查与需求核对，可选开启实证对抗审查。</p>
        </div>
        <div class="pillar">
          <h4>证据先于口号</h4>
          <p>每个 Issue 必须能独立演示；每条 <code>/walkthrough</code> 结论标明「已实测 / 代码推断 / 未验证」；仓库自带 <code>scripts/validate.py</code> 与 CI 门禁。</p>
        </div>
      </div>
    </section>

    <section id="install">
      <h2>2. 安装与仓库初始化</h2>
      <p>通过 <code>skills</code> CLI 一键安装到本机 Agent：</p>
      <pre><code>npx skills add smallnest/goal-workflow</code></pre>
      <p>前置环境：<code>git</code>、Python 3（纯标准库，无需额外 pip 依赖），以及按需使用的 <code>gh</code>（GitHub）或 <code>glab</code>（GitLab 含自建实例）。</p>
      <p>首次进入业务仓库时运行一次初始化，生成的 <code>docs/agents/workflow.md</code> 示例如下：</p>
      <pre><code># Goal Workflow Contract (GitHub)
- **Tracker:** github (gh CLI)
- **Default branch:** main
- **Build:** go build ./...
- **Lint:** golangci-lint run
- **Test:** go test ./...
- **Domain docs:** GLOSSARY.md, docs/adr/</code></pre>
    </section>

    <section id="workflow">
      <h2>3. 端到端工作流与路径选择</h2>
      <figure class="diagram">
{_workflow_svg(True, standalone=False)}
      </figure>
      <pre><code>/goal-workflow-setup (一次初始化)
  ↓
/prd (含决策树追问) → /spec (可选，契约+取舍) → /to-issues (垂直切片+依赖边)
  ↓
/implement-it (单任务 TDD+接缝)  或  /loop-it (串行批处理)  或  /graph (并发→集成支路)
  ↓
/review-it (独立双轴+可选对抗实证) → /ship-it (轻量证据+风险评估)
  ↓
日常配套：/debug-it · /verify-it · /retro-it · /walkthrough · /understand · /code-to-spec · /smell · /refactor（按需，不绑死主链）</code></pre>
      <div class="table-wrap">
        <table>
          <thead><tr><th>任务规模</th><th>推荐路径</th><th>隔离与合并方式</th></tr></thead>
          <tbody>
            <tr><td>单个小功能 / 单张 Issue（1 个上下文可完成）</td><td><code>/prd</code>（可选）→ <code>/implement-it</code> → <code>/ship-it</code></td><td>单功能分支，垂直 TDD + 独立 <code>/review-it</code></td></tr>
            <tr><td>多个强耦合 Issue 需顺序推进</td><td><code>/prd</code> → <code>/spec</code> → <code>/to-issues</code> → <code>/loop-it</code></td><td>串行逐单切换分支，<code>.loop-state.json</code> 断点续跑</td></tr>
            <tr><td>多模块可并行开发的大型特性</td><td><code>/prd</code> → <code>/spec</code> → <code>/to-issues</code> → <code>/graph</code></td><td>波次内多 worktree 并发，屏障处依次合入<strong>单条集成支路</strong>，最后统一评审</td></tr>
          </tbody>
        </table>
      </div>
    </section>

    <section id="core-spine">
      <h2>4. 核心交付主链 ({len(core)})</h2>
      <p>从项目初始化到代码合入的主干流程。若任务很小，可直接跳过中间环节从 <code>/implement-it</code> 起步。</p>
{core_blocks}
    </section>

    <section id="companions">
      <h2>5. 工程配套技能 ({len(comp)})</h2>
      <p>围绕排障、端到端验证、复盘防呆、走查审阅、坏味道重构与超人模式极限打磨的独立工具，按需随时调用。</p>
{comp_blocks}
    </section>

    <section id="skill-modes">
      <h2>6. 技能可选模式详解 ({mode_count})</h2>
      <p>部分核心与配套技能默认走轻量快速路径，只在传入特定 flag 或满足场景条件时加载更重的能力与 <code>references/</code> 规范，避免平时浪费上下文。</p>
{mode_blocks}
    </section>

    <section id="scenarios">
      <h2>7. 典型实战场景</h2>
      <div class="scenarios">
        <div class="pillar">
          <h4>场景 A：从零做一个中等复杂新功能</h4>
          <p><code>/goal-workflow-setup</code> → <code>/prd</code>（澄清核心分叉）→ <code>/spec</code>（对齐测试接缝与取舍）→ <code>/to-issues</code> → <code>/loop-it</code> 或 <code>/graph</code> → <code>/walkthrough</code> → <code>/ship-it</code>。</p>
        </div>
        <div class="pillar">
          <h4>场景 B：定位疑难 Bug 或性能退化</h4>
          <p>直接运行 <code>/debug-it</code>（先造红灯复现与最小化样本，再列 3–5 个假设定位根因与真实瓶颈）→ <code>/review-it</code> → 若属同类反复踩坑，跑一次 <code>/retro-it</code> 固化进 CI/类型。</p>
        </div>
        <div class="pillar">
          <h4>场景 C：接手陌生或历史遗留项目</h4>
          <p><code>/code-to-spec</code> 逆向摸清真实架构 → <code>/smell</code> / <code>/smell --audit</code> 找出热点坏味道、演进惯性与 Say-Do Gap → <code>/verify-it</code> 搭起端到端回归脚本 → 再用 <code>/refactor</code> 小步手术式改造。</p>
        </div>
        <div class="pillar">
          <h4>场景 D：快速审阅 AI 刚写完的一批改动</h4>
          <p>运行 <code>/understand</code> 生成左侧文件树 + 右侧逐段需求/人话解释网页，重点确认标注为「推测意图」的改动，再决定是否运行 <code>/review-it --adversarial</code>。</p>
        </div>
      </div>
    </section>

    <section id="comparison">
      <h2>8. 与 Matt's Skills / pstack 对比</h2>
      <p><strong>Goal Workflow v2.0</strong> 取两者之长并保持低维护税：吸收 <strong>Matt's Skills</strong> 的单文件极简、仓库契约（<code>setup</code>）与垂直切片思想，同时引入 <strong>pstack</strong> 的独立评审门禁、对抗实证与脚本化自检，但不照搬其重型多模型运行时。</p>
      <div class="table-wrap">
        <table>
          <thead><tr><th>维度</th><th>Goal Workflow v2.0</th><th>Matt's Skills</th><th>pstack</th></tr></thead>
          <tbody>
            <tr><td><strong>定位与设计哲学</strong></td><td>平衡型全链路研发工作流：轻量可组合 + 开箱即用门禁</td><td>Unix 风格超短原子技能 + 显式上下文指针（最低上下文负载）</td><td>强纪律研发编排框架：Playbook + 叶子原则按需加载</td></tr>
            <tr><td><strong>体量与学习成本</strong></td><td>{len(skills)} 个技能（单文件均 ≤160 行，文档按需下沉 <code>references/</code>）</td><td>19+ 个独立核心技能（均长 ~75 行，极少脚本封装）</td><td>70+ 个技能、22 个 Playbook、多套宿主映射与 Hook</td></tr>
            <tr><td><strong>仓库契约</strong></td><td><code>/goal-workflow-setup</code> 写入 <code>docs/agents/workflow.md</code>（GitHub/GitLab/Local + 验证命令）</td><td><code>setup-matt-pocock-skills</code> 写入 <code>docs/agents/*.md</code>（含 Triage 词表与 Domain 规则）</td><td><code>/setup-pstack</code> 生成 <code>pstack-models.md</code>，聚焦各角色模型与推理强度</td></tr>
            <tr><td><strong>需求与规划</strong></td><td><code>/prd</code>（决策树追问 + 可选 <code>--strict</code> EARS/DbC）→ <code>/spec</code> → <code>/to-issues</code></td><td><code>wayfinder</code>（迷雾探索图）→ <code>grilling</code> → <code>domain-modeling</code> → <code>to-spec</code> → <code>to-tickets</code></td><td><code>architect</code>（边界/类型先定）+ <code>figure-it-out</code>（开放难题实验循环）</td></tr>
            <tr><td><strong>实现与并发模型</strong></td><td><code>/implement-it</code>（单任务） / <code>/loop-it</code>（串行检查点） / <code>/graph</code>（波次 worktree 合入单条集成支路）</td><td><code>implement</code> / <code>implement-spec</code>（worktree 并发合入单条集成支路）</td><td><code>feature</code> Playbook 委派 worktree 子 Agent，支持 <code>swarm</code> 与多方案 <code>arena</code> 竞跑</td></tr>
            <tr><td><strong>评审与验证门禁</strong></td><td><code>/review-it</code> 强制独立双轴（Standards vs Spec）+ 可选 <code>--adversarial</code> 实证 / <code>--strict</code>；配 <code>/verify-it</code></td><td><code>code-review</code> 并行双轴审查，偏重人类把关与 <code>tdd</code> 接缝</td><td>严禁自审放行（<code>BLOCKED: independent review</code>），<code>interrogate</code> 多模型实证对抗</td></tr>
            <tr><td><strong>多模型调度与 Hook</strong></td><td>宿主无关，不绑定特定模型表或 PreToolUse Hook</td><td>宿主无关，纯技能组合</td><td>原生按角色路由模型/推理档位，带多宿主转换表与权限 Hook</td></tr>
            <tr><td><strong>可观测交付与自检</strong></td><td>自带 <code>/walkthrough</code>（HTML+证据溯源）、<code>/understand</code>（交互 diff）、<code>scripts/validate.py</code> + CI</td><td>自带 <code>pr</code>（Evidence/Merge Danger）与 <code>retro</code></td><td>自带 <code>show-me-your-work</code>、<code>ketchup</code> 与脚本/Playbook 校验器</td></tr>
          </tbody>
        </table>
      </div>
      <div class="pillars">
        <div class="pillar">
          <h4>什么时候选 Goal Workflow</h4>
          <p>想要一套<strong>开箱即用、有完整主链（PRD → SPEC → Issue → 实现 → 评审 → 交付）</strong>，同时支持 GitHub / 自建 GitLab / 本地任务、且不想折腾复杂多模型路由配置。</p>
        </div>
        <div class="pillar">
          <h4>什么时候选 Matt's Skills</h4>
          <p>偏爱<strong>极度克制的原子工具</strong>（尤其 <code>wayfinder</code> 长周期迷雾探索、<code>domain-modeling</code> 词汇表驱动），希望按自己习惯自由拼装提示词工作流。</p>
        </div>
        <div class="pillar">
          <h4>什么时候选 pstack</h4>
          <p>需要<strong>多模型/多推理档位编排、竞争式方案对比（<code>arena</code>）与多模型对抗审查（<code>interrogate</code>）</strong>，且愿意维护配套的模型路由配置与运行时 Hook。</p>
        </div>
      </div>
    </section>

    <section id="faq">
      <h2>9. 常见问题 (FAQ)</h2>
      <div class="faq-list">
        <details open>
          <summary>为什么 <code>/graph</code> 不让并发子 Agent 各自直接跑 <code>/ship-it</code>？</summary>
          <p>多个并发分支同时向 <code>main</code> 发起 <code>gh pr merge</code> 会立刻撞上 branch out-of-date、CI 排队和半成品状态污染。v2.0 改为先在本地波次屏障处依次合入<strong>同一条集成支路</strong>并跑全量测试，全部波次完成后再统一做一次独立 <code>/review-it</code> 与交付。</p>
        </details>
        <details>
          <summary>仓库没有联网或不能装 Python <code>markdown</code> 包时，<code>/walkthrough</code> 还能出 HTML 吗？</summary>
          <p>可以。<code>skills/walkthrough/scripts/md2html.py</code> 内置纯标准库 Markdown + 目录渲染器，零外部依赖即可生成带左侧目录栏的完整 HTML；若环境已安装 <code>markdown</code> 库则自动切换使用。</p>
        </details>
        <details>
          <summary>如何支持私有 GitLab 或无远程仓库的本地项目？</summary>
          <p>在 <code>/goal-workflow-setup</code> 中选择 GitLab（记录自建域名到 <code>docs/agents/workflow.md</code>，配合 <code>glab</code> / <code>GITLAB_HOST</code>）或 Local 模式（将卡片存放在 <code>.goal-workflow/issues/&lt;feature&gt;/</code>）。</p>
        </details>
        <details>
          <summary>为什么单文件严格限制在 160 行以内？</summary>
          <p>过长的提示词会稀释关键约束、升高执行方差。仓库通过 <code>scripts/validate.py</code> 与 GitHub Actions CI 自动校验行数上限、引用链接有效性、禁用词及文档同步状态。</p>
        </details>
      </div>
    </section>"""
    else:
        toc_sections = f"""        <li class="toc-group"><a href="#overview">1. Overview &amp; Principles</a></li>
        <li class="toc-group"><a href="#install">2. Installation &amp; Setup</a></li>
        <li class="toc-group"><a href="#workflow">3. End-to-End Pipeline</a></li>
        <li class="toc-group"><a href="#core-spine">4. Core Delivery Spine ({len(core)})</a>
          <ol>
{toc_core_links}
          </ol>
        </li>
        <li class="toc-group"><a href="#companions">5. Engineering Companions ({len(comp)})</a>
          <ol>
{toc_comp_links}
          </ol>
        </li>
        <li class="toc-group"><a href="#skill-modes">6. Skill Modes &amp; Flags ({mode_count})</a>
          <ol>
{toc_mode_links}
          </ol>
        </li>
        <li class="toc-group"><a href="#scenarios">7. Common Scenarios</a></li>
        <li class="toc-group"><a href="#comparison">8. Comparison: Matt's Skills &amp; pstack</a></li>
        <li class="toc-group"><a href="#faq">9. FAQ</a></li>"""

        body_sections = f"""    <section id="overview">
      <h2>1. Overview &amp; Principles</h2>
      <p><strong>Goal Workflow</strong> is a cohesive engineering skill suite for Claude Code, Codex, OpenCode, and Antigravity CLI, designed around four strict rules:</p>
      <div class="pillars">
        <div class="pillar">
          <h4>Lean ≤160-Line Skills</h4>
          <p>Every <code>SKILL.md</code> stays under 160 lines. Heavy templates and formal specs are disclosed into <code>references/</code> only when needed, keeping model attention sharp.</p>
        </div>
        <div class="pillar">
          <h4>Single Repo Contract</h4>
          <p><code>/goal-workflow-setup</code> writes <code>docs/agents/workflow.md</code> once (tracker, default branch, build/test/lint commands) so every skill operates without guessing.</p>
        </div>
        <div class="pillar">
          <h4>Independent Review Gate</h4>
          <p>Implementers never self-approve. <code>/review-it</code> dispatches fresh parallel subagents for Standards and Spec review, with optional Proof-by-Run adversarial testing.</p>
        </div>
        <div class="pillar">
          <h4>Proof Over Prose</h4>
          <p>Every Issue must be demoable; every <code>/walkthrough</code> claim carries provenance; CI enforces skill hygiene, links, scripts, and doc sync via <code>scripts/validate.py</code>.</p>
        </div>
      </div>
    </section>

    <section id="install">
      <h2>2. Installation &amp; Setup</h2>
      <p>Install the skill suite with one command:</p>
      <pre><code>npx skills add smallnest/goal-workflow</code></pre>
      <p>Prerequisites: <code>git</code>, Python 3 (stdlib only), and <code>gh</code> (GitHub) or <code>glab</code> (GitLab, including self-hosted) if using a remote tracker.</p>
      <p>Run <code>/goal-workflow-setup</code> once per project to generate <code>docs/agents/workflow.md</code>:</p>
      <pre><code># Goal Workflow Contract (GitHub)
- **Tracker:** github (gh CLI)
- **Default branch:** main
- **Build:** go build ./...
- **Lint:** golangci-lint run
- **Test:** go test ./...
- **Domain docs:** GLOSSARY.md, docs/adr/</code></pre>
    </section>

    <section id="workflow">
      <h2>3. End-to-End Pipeline</h2>
      <figure class="diagram">
{_workflow_svg(False, standalone=False)}
      </figure>
      <pre><code>/goal-workflow-setup (one-time)
  ↓
/prd (frontier grilling) → /spec (optional: seams + tradeoffs) → /to-issues (vertical slices + edges)
  ↓
/implement-it (single TDD+seams)  OR  /loop-it (serial batch)  OR  /graph (parallel -> integration branch)
  ↓
/review-it (independent Two-Axis + optional adversarial) → /ship-it (evidence + Merge Danger)
  ↓
Companions (on-demand): /debug-it · /verify-it · /retro-it · /walkthrough · /understand · /code-to-spec · /smell · /refactor</code></pre>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Task Size</th><th>Recommended Path</th><th>Isolation &amp; Merge Model</th></tr></thead>
          <tbody>
            <tr><td>Single focused feature / ticket</td><td><code>/prd</code> (optional) → <code>/implement-it</code> → <code>/ship-it</code></td><td>Single feature branch, vertical TDD + independent <code>/review-it</code></td></tr>
            <tr><td>Coupled multi-issue backlog</td><td><code>/prd</code> → <code>/spec</code> → <code>/to-issues</code> → <code>/loop-it</code></td><td>Sequential fresh subagents with <code>.loop-state.json</code> resume</td></tr>
            <tr><td>Parallelizable multi-module work</td><td><code>/prd</code> → <code>/spec</code> → <code>/to-issues</code> → <code>/graph</code></td><td>Parallel worktrees per wave → sequential barrier merge into <strong>one integration branch</strong> → unified review</td></tr>
          </tbody>
        </table>
      </div>
    </section>

    <section id="core-spine">
      <h2>4. Core Delivery Spine ({len(core)})</h2>
      <p>The primary delivery path from setup through merge. Skip optional steps whenever a task fits cleanly in one context window.</p>
{core_blocks}
    </section>

    <section id="companions">
      <h2>5. Engineering Companions ({len(comp)})</h2>
      <p>On-demand skills for root-cause debugging, end-to-end verification harnesses, retrospectives, code walkthroughs, structural cleanup, and Superman-mode extreme overhaul.</p>
{comp_blocks}
    </section>

    <section id="skill-modes">
      <h2>6. Skill Modes &amp; Flags ({mode_count})</h2>
      <p>Several core and companion skills keep their default path fast and disclose heavier rigor or flags into on-demand modes and <code>references/</code> files only when requested.</p>
{mode_blocks}
    </section>

    <section id="scenarios">
      <h2>7. Common Scenarios</h2>
      <div class="scenarios">
        <div class="pillar">
          <h4>Scenario A: Non-trivial new feature</h4>
          <p><code>/goal-workflow-setup</code> → <code>/prd</code> → <code>/spec</code> (agree seams &amp; tradeoffs) → <code>/to-issues</code> → <code>/loop-it</code> or <code>/graph</code> → <code>/walkthrough</code> → <code>/ship-it</code>.</p>
        </div>
        <div class="pillar">
          <h4>Scenario B: Hard bug or perf regression</h4>
          <p>Run <code>/debug-it</code> (build red loop, minimise, rank 3–5 hypotheses, fix root cause + regression test) → <code>/review-it</code> → <code>/retro-it</code> if recurring.</p>
        </div>
        <div class="pillar">
          <h4>Scenario C: Onboarding onto an undocumented repo</h4>
          <p><code>/code-to-spec</code> to map ground truth → <code>/smell</code> / <code>/smell --audit</code> for hotspot, trajectory &amp; say-do diagnosis → <code>/verify-it</code> for live user-POV verification → <code>/refactor</code> in small steps.</p>
        </div>
        <div class="pillar">
          <h4>Scenario D: Reviewing fresh AI-generated changes</h4>
          <p>Run <code>/understand</code> to inspect the diff tree alongside requirement annotations, then run <code>/review-it --adversarial</code> before committing.</p>
        </div>
      </div>
    </section>

    <section id="comparison">
      <h2>8. Comparison: Matt's Skills &amp; pstack</h2>
      <p><strong>Goal Workflow v2.0</strong> sits deliberately in the sweet spot between both ecosystems: borrowing <strong>Matt's Skills</strong>'s compact single-contract design and vertical slicing, plus <strong>pstack</strong>'s independent reviewer gate and proof-by-run rigor — without pstack's heavy multi-model runtime tax.</p>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Dimension</th><th>Goal Workflow v2.0</th><th>Matt's Skills</th><th>pstack</th></tr></thead>
          <tbody>
            <tr><td><strong>Philosophy</strong></td><td>Balanced end-to-end pipeline: cohesive spine + out-of-the-box guardrails</td><td>Minimalist Unix-style atomic skills + explicit context pointers</td><td>Strict engineering harness: playbooks + on-demand principle skills</td></tr>
            <tr><td><strong>Footprint</strong></td><td>{len(skills)} skills (every <code>SKILL.md</code> ≤160 lines; deep refs in <code>references/</code>)</td><td>19+ lean core skills (~75 lines avg, almost no helper scripts)</td><td>70+ skills, 22 playbooks, 12 runtime tool maps &amp; hooks</td></tr>
            <tr><td><strong>Repo Contract</strong></td><td><code>/goal-workflow-setup</code> writes <code>docs/agents/workflow.md</code> (GitHub/GitLab/Local + check commands)</td><td><code>setup-matt-pocock-skills</code> writes <code>docs/agents/*.md</code> (tracker, triage labels, domain docs)</td><td><code>/setup-pstack</code> writes <code>pstack-models.md</code> for per-role models &amp; effort levels</td></tr>
            <tr><td><strong>Discovery &amp; Spec</strong></td><td><code>/prd</code> (frontier grilling + opt-in <code>--strict</code> EARS/DbC) → <code>/spec</code> → <code>/to-issues</code></td><td><code>wayfinder</code> (fog-of-war map) → <code>grilling</code> → <code>domain-modeling</code> → <code>to-spec</code> → <code>to-tickets</code></td><td><code>architect</code> (boundaries/types first) + <code>figure-it-out</code> (open-ended lab loop)</td></tr>
            <tr><td><strong>Execution &amp; Concurrency</strong></td><td><code>/implement-it</code> (single) / <code>/loop-it</code> (serial) / <code>/graph</code> (wave worktrees → single integration branch)</td><td><code>implement</code> / <code>implement-spec</code> (worktrees merging into one integration branch)</td><td><code>feature</code> playbook worktree delegation, <code>swarm</code> fan-out, and competing <code>arena</code> bakeoffs</td></tr>
            <tr><td><strong>Review &amp; Verification</strong></td><td><code>/review-it</code> independent Two-Axis + opt-in <code>--adversarial</code> / <code>--strict</code>; <code>/verify-it</code></td><td><code>code-review</code> parallel Two-Axis + seam-based <code>tdd</code></td><td>Non-bypassable independent review (<code>BLOCKED: independent review</code>) + multi-model <code>interrogate</code></td></tr>
            <tr><td><strong>Model Routing &amp; Hooks</strong></td><td>Runtime-agnostic; no model override sheet or PreToolUse hook needed</td><td>Runtime-agnostic; pure prompt skills</td><td>Per-role model/effort routing, diverse judge panels &amp; pre-tool hooks</td></tr>
            <tr><td><strong>Artifacts &amp; Self-Checks</strong></td><td><code>/walkthrough</code> (HTML+provenance), <code>/understand</code> (diff web UI), <code>scripts/validate.py</code> + CI</td><td><code>pr</code> (Evidence / Merge Danger) + <code>retro</code></td><td><code>show-me-your-work</code>, <code>ketchup</code> + playbook/script validators</td></tr>
          </tbody>
        </table>
      </div>
      <div class="pillars">
        <div class="pillar">
          <h4>Choose Goal Workflow when</h4>
          <p>You want a <strong>cohesive, batteries-included spine</strong> (PRD → SPEC → Issues → Implement → Review → Ship) supporting GitHub, self-hosted GitLab, and Local tickets without maintaining model-routing configs.</p>
        </div>
        <div class="pillar">
          <h4>Choose Matt's Skills when</h4>
          <p>You want <strong>ultra-minimal building blocks</strong> — especially <code>wayfinder</code> for multi-session fog-of-war planning and <code>domain-modeling</code> — to compose freely around your own habits.</p>
        </div>
        <div class="pillar">
          <h4>Choose pstack when</h4>
          <p>You want <strong>multi-model orchestration, competing <code>arena</code> bakeoffs, and cross-family adversarial <code>interrogate</code> panels</strong>, and are happy to maintain role/model sheets and runtime hooks.</p>
        </div>
      </div>
    </section>

    <section id="faq">
      <h2>9. FAQ</h2>
      <div class="faq-list">
        <details open>
          <summary>Why doesn't <code>/graph</code> let parallel subagents run <code>/ship-it</code> directly to <code>main</code>?</summary>
          <p>Concurrent PR merges race on branch updates, queue CI needlessly, and leave half-integrated states on <code>main</code>. Merging passing wave branches sequentially into one shared integration branch keeps CI deterministic and runs a single unified <code>/review-it</code> before shipping.</p>
        </details>
        <details>
          <summary>Does <code>/walkthrough</code> HTML rendering work offline without third-party pip packages?</summary>
          <p>Yes. <code>skills/walkthrough/scripts/md2html.py</code> includes a built-in Python stdlib Markdown + TOC renderer and automatically upgrades to the <code>markdown</code> package when present.</p>
        </details>
        <details>
          <summary>How do self-hosted GitLab and offline/local projects work?</summary>
          <p>Run <code>/goal-workflow-setup</code> once and pick GitLab (recording your host for <code>glab</code>) or Local markdown (storing per-feature tickets under <code>.goal-workflow/issues/</code>).</p>
        </details>
        <details>
          <summary>How does the repo keep its own skills and docs from drifting?</summary>
          <p><code>scripts/validate.py</code> runs in CI on every push/PR to enforce the 160-line cap, valid links, zero banned/ghost references, valid scripts, and doc sync via <code>scripts/generate_docs.py --check</code>.</p>
        </details>
      </div>
    </section>"""

    footer_text = (
        "由 <code>scripts/generate_docs.py</code> 从 <code>skills/*/SKILL.md</code> 与 <code>.claude-plugin/plugin.json</code> 自动生成 · "
        f'<a href="https://github.com/smallnest/goal-workflow">GitHub 仓库</a>'
        if is_cn
        else "Generated from <code>skills/*/SKILL.md</code> and <code>.claude-plugin/plugin.json</code> via <code>scripts/generate_docs.py</code> · "
        '<a href="https://github.com/smallnest/goal-workflow">GitHub</a>'
    )

    return f"""<!DOCTYPE html>
<html lang="{'zh-CN' if is_cn else 'en'}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <style>
    :root {{
      --bg: #FAF9F6; --surface: #FFFFFF; --rail: #F3F1EA; --ink: #1F1E1D;
      --ink-soft: #5C5A56; --muted: #7C7770; --border: #E8E4DE;
      --accent: #D97757; --accent-soft: #F7EAE4; --code-bg: #F3F1EA;
      --rail-w: 268px;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      background: var(--bg); color: var(--ink);
      font: 15px/1.7 -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", sans-serif;
    }}
    nav.toc {{
      position: fixed; top: 0; left: 0; bottom: 0; width: var(--rail-w);
      background: var(--rail); border-right: 1px solid var(--border);
      padding: 28px 18px 36px; overflow-y: auto;
    }}
    .brand {{ font-size: 16px; font-weight: 700; color: var(--ink); margin-bottom: 4px; }}
    .brand-sub {{ font-size: 12px; color: var(--muted); margin-bottom: 14px; }}
    .rail-actions {{ display: flex; gap: 8px; margin-bottom: 18px; padding-bottom: 14px; border-bottom: 1px solid var(--border); }}
    .pill-btn {{
      display: inline-block; padding: 4px 10px; border-radius: 6px; font-size: 12px;
      border: 1px solid var(--border); background: var(--surface); color: var(--ink); text-decoration: none;
    }}
    .pill-btn:hover {{ border-color: var(--accent); color: var(--accent); }}
    nav.toc ol {{ list-style: none; }}
    nav.toc li.toc-group > a {{
      display: block; padding: 5px 10px; font-size: 13px; font-weight: 600;
      color: var(--ink); text-decoration: none; border-radius: 6px; margin-top: 4px;
    }}
    nav.toc li.toc-group ol a {{
      display: block; padding: 3px 10px 3px 20px; font-size: 12.5px;
      color: var(--ink-soft); text-decoration: none; border-left: 2px solid transparent; border-radius: 0 5px 5px 0;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    nav.toc a:hover {{ color: var(--accent); }}
    nav.toc a.active {{ color: var(--accent); background: var(--accent-soft); border-left-color: var(--accent); }}
    .page {{ margin-left: var(--rail-w); padding: 40px 44px 80px; }}
    .wrap {{ max-width: 920px; margin: 0 auto; }}
    header.hero {{ border-bottom: 1px solid var(--border); padding-bottom: 24px; margin-bottom: 34px; }}
    header.hero h1 {{ font-size: 32px; letter-spacing: -0.02em; margin-bottom: 8px; }}
    header.hero p {{ color: var(--ink-soft); font-size: 15.5px; max-width: 780px; }}
    .hero-cta {{ margin-top: 14px; margin-bottom: 0; }}
    .cta-btn {{
      display: inline-block; padding: 8px 14px; border-radius: 8px; background: var(--accent);
      color: #fff; font-size: 13.5px; font-weight: 600; text-decoration: none;
    }}
    .cta-btn:hover {{ background: #B85C3B; color: #fff; }}
    section {{ margin-bottom: 46px; scroll-margin-top: 24px; }}
    h2 {{
      font-size: 21px; margin-bottom: 16px; padding-bottom: 8px;
      border-bottom: 1px solid var(--border); display: flex; align-items: center; gap: 10px;
    }}
    h2::before {{ content: ""; width: 4px; height: 18px; background: var(--accent); border-radius: 2px; flex-shrink: 0; }}
    p {{ margin-bottom: 12px; }}
    code {{
      background: var(--code-bg); padding: 2px 6px; border-radius: 4px;
      font: 13px/1.45 ui-monospace, SFMono-Regular, Menlo, monospace; color: #8A3D23;
    }}
    pre {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
      padding: 14px 16px; overflow-x: auto; margin: 12px 0;
    }}
    pre code {{ background: none; padding: 0; color: var(--ink); font-size: 13px; line-height: 1.55; }}
    .pillars, .scenarios {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 14px; margin-top: 12px; }}
    .pillar {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px; }}
    .pillar h4 {{ font-size: 15px; margin-bottom: 6px; color: var(--ink); }}
    .pillar p {{ font-size: 13.5px; color: var(--ink-soft); margin: 0; }}
    .diagram {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 14px; margin: 14px 0 18px; }}
    .diagram svg {{ width: 100%; height: auto; display: block; }}
    .table-wrap {{ overflow-x: auto; border: 1px solid var(--border); border-radius: 10px; background: var(--surface); }}
    table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    th, td {{ text-align: left; padding: 10px 14px; border-bottom: 1px solid var(--border); vertical-align: top; }}
    th {{ background: var(--rail); font-weight: 600; color: var(--ink-soft); font-size: 13px; }}
    tr:last-child td {{ border-bottom: 0; }}
    .skill-doc {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
      padding: 20px 22px; margin-bottom: 16px; scroll-margin-top: 20px;
    }}
    .skill-head {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; margin-bottom: 8px; }}
    .skill-head h3 {{ font-size: 16.5px; line-height: 1.4; }}
    .skill-head h3 code {{ font-size: 15px; color: var(--accent); background: var(--accent-soft); }}
    .src-link {{ font-size: 12.5px; color: var(--muted); text-decoration: none; white-space: nowrap; }}
    .src-link:hover {{ color: var(--accent); }}
    .meta-grid {{
      display: grid; grid-template-columns: 1fr; gap: 6px; font-size: 13.5px;
      background: var(--bg); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; margin: 10px 0 12px;
    }}
    .meta-k {{ font-weight: 600; color: var(--ink-soft); }}
    .skill-doc h4 {{ font-size: 13.5px; color: var(--ink-soft); margin-bottom: 6px; }}
    .skill-doc ul {{ padding-left: 20px; margin-bottom: 10px; font-size: 14px; }}
    .skill-doc li {{ margin: 4px 0; }}
    .faq-list details {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
      padding: 12px 16px; margin-bottom: 10px;
    }}
    .faq-list summary {{ font-weight: 600; cursor: pointer; }}
    .faq-list details p {{ margin: 8px 0 0; font-size: 14px; color: var(--ink-soft); }}
    footer {{ margin-top: 36px; padding-top: 18px; border-top: 1px solid var(--border); font-size: 13px; color: var(--muted); }}
    footer a {{ color: var(--accent); text-decoration: none; }}
    @media (max-width: 960px) {{
      nav.toc {{ position: static; width: auto; border-right: 0; border-bottom: 1px solid var(--border); }}
      .page {{ margin-left: 0; padding: 24px 18px 60px; }}
    }}
  </style>
</head>
<body>
  <nav class="toc">
    <div class="brand">Goal Workflow</div>
    <div class="brand-sub">v2.0 · {len(skills)} {'个工程技能' if is_cn else 'Engineering Skills'}</div>
    <div class="rail-actions">
      <a class="pill-btn" href="quickstart.html">{'⚡ 快速上手' if is_cn else '⚡ Quickstart'}</a>
      <a class="pill-btn" href="{switch_href}">{switch_label}</a>
      <a class="pill-btn" href="https://github.com/smallnest/goal-workflow" target="_blank" rel="noopener">GitHub</a>
    </div>
    <ol>
{toc_sections}
    </ol>
  </nav>
  <main class="page">
    <div class="wrap">
      <header class="hero">
        <h1>Goal Workflow</h1>
        <p>{html.escape(subtitle)}</p>
        <p class="hero-cta"><a class="cta-btn" href="quickstart.html">{quickstart}</a></p>
      </header>
{body_sections}
      <footer>{footer_text}</footer>
    </div>
  </main>
  <script>
    (function () {{
      var links = Array.prototype.slice.call(document.querySelectorAll('nav.toc a[href^="#"]'));
      var map = {{}};
      links.forEach(function (a) {{ map[a.getAttribute('href').slice(1)] = a; }});
      var targets = Object.keys(map).map(function (id) {{ return document.getElementById(id); }}).filter(Boolean);
      var active = null;
      function update() {{
        var y = window.scrollY + window.innerHeight * 0.22;
        var best = targets[0] || null;
        for (var i = 0; i < targets.length; i++) {{
          if (targets[i].offsetTop <= y) best = targets[i];
          else break;
        }}
        if (active) active.classList.remove('active');
        active = best ? map[best.id] : null;
        if (active) active.classList.add('active');
      }}
      window.addEventListener('scroll', update, {{ passive: true }});
      update();
    }})();
  </script>
</body>
</html>
"""


def _quickstart_flow_svg(is_cn: bool) -> str:
    """Render the polished 5-tier delivery pipeline diagram for quickstart.html."""
    if is_cn:
        t = {
            "meta": "GOAL WORKFLOW · v2.0 PIPELINE · /goal",
            "legend": f"10 核心主链 · {sum(1 for d in SKILL_DOCS.values() if d['cat'] == 'companion')} 配套",
            "setup_sub": "一次初始化 · 生成 docs/agents/workflow.md",
            "setup_tag": "每仓库一次",
            "rail1": "初始化",
            "rail2": "规划拆解",
            "rail3": "实现执行",
            "rail4": "评审交付",
            "rail5": "按需配套",
            "prd_sub": "决策树追问",
            "spec_sub": "可选 · 契约 + 取舍",
            "spec_tag": "可选",
            "issues_sub": "垂直切片 + 依赖边",
            "impl_sub": "单任务 TDD + 接缝",
            "loop_sub": "串行批处理",
            "graph_sub": "并发 → 集成支路",
            "review_sub": "独立双轴 + 可选对抗实证",
            "ship_sub": "轻量证据 + 风险评估",
            "or": "或",
            "comp_head": "按需调用，不绑死主链 · 随时介入排障、验证、复盘与重构",
            "row1_label": "日常配套",
            "row2_label": "审阅与重构",
            "comp_stat_label": "工程配套技能",
        }
        setup_tag_w, spec_tag_w = 86, 40
    else:
        t = {
            "meta": "GOAL WORKFLOW · v2.0 PIPELINE · /goal",
            "legend": f"10 core + {sum(1 for d in SKILL_DOCS.values() if d['cat'] == 'companion')} companions",
            "setup_sub": "One-time setup · writes docs/agents/workflow.md",
            "setup_tag": "once per repo",
            "rail1": "Setup",
            "rail2": "Plan & slice",
            "rail3": "Execute",
            "rail4": "Review & ship",
            "rail5": "Companions",
            "prd_sub": "Frontier grilling",
            "spec_sub": "Optional · seams & tradeoffs",
            "spec_tag": "Optional",
            "issues_sub": "Vertical slices + blockers",
            "impl_sub": "Single-task TDD + seams",
            "loop_sub": "Checkpointed serial",
            "graph_sub": "Parallel → integration",
            "review_sub": "Two-axis + adversarial proof",
            "ship_sub": "Evidence + Merge Danger",
            "or": "or",
            "comp_head": "On demand — never blocks the main chain",
            "row1_label": "Daily",
            "row2_label": "Insight & refactor",
            "comp_stat_label": "companions",
        }
        setup_tag_w, spec_tag_w = 108, 64

    mono = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
    font = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', sans-serif"

    palettes = {
        "setup": {"border": "#D97757", "fill": "url(#g-setup)", "icon_bg": "#F7DDCC", "icon": "#B85C3B", "sw": "1.8", "sub": "#8A624F"},
        "neutral": {"border": "#D8D2C8", "fill": "url(#g-neutral)", "icon_bg": "#F3F1EA", "icon": "#7C7770", "sw": "1.4", "sub": "#7C7770"},
        "dashed": {"border": "#C7BFB4", "fill": "url(#g-neutral)", "icon_bg": "#F3F1EA", "icon": "#7C7770", "sw": "1.4", "sub": "#7C7770"},
        "coral": {"border": "#D97757", "fill": "url(#g-coral)", "icon_bg": "#FBE3D5", "icon": "#C2603F", "sw": "1.5", "sub": "#8B6A5A"},
        "green": {"border": "#3D7A5A", "fill": "url(#g-green)", "icon_bg": "#DCEFE3", "icon": "#2F6F4E", "sw": "1.5", "sub": "#5D7E6C"},
        "blue": {"border": "#2B6CB0", "fill": "url(#g-blue)", "icon_bg": "#DAE9F8", "icon": "#2B6CB0", "sw": "1.5", "sub": "#5C7796"},
    }

    icons = {
        "setup": '<path d="M4 7h5M13 7h7M4 12h10M18 12h2M4 17h2M10 17h10"/><circle cx="11" cy="7" r="2"/><circle cx="16" cy="12" r="2"/><circle cx="8" cy="17" r="2"/>',
        "prd": '<path d="M4.5 4.5h15a2.2 2.2 0 0 1 2.2 2.2v7.1a2.2 2.2 0 0 1-2.2 2.2h-6.3L9 19.6v-3.6H4.5a2.2 2.2 0 0 1-2.2-2.2V6.7a2.2 2.2 0 0 1 2.2-2.2Z"/><path d="M9.9 8.4a2.2 2.2 0 1 1 3.2 2c-.7.5-1.1.9-1.1 1.8"/><circle cx="12" cy="14.7" r="0.7" fill="{c}" stroke="none"/>',
        "spec": '<path d="M12 3.5 20.5 8 12 12.5 3.5 8 12 3.5Z"/><path d="M3.5 12.2 12 16.7l8.5-4.5"/><path d="M3.5 16.2 12 20.7l8.5-4.5"/>',
        "issues": '<rect x="4" y="3.5" width="16" height="17" rx="2.5"/><path d="M8 8.2l1.2 1.2 2.3-2.3"/><path d="M8 14.2l1.2 1.2 2.3-2.3"/><path d="M14 8.5h3"/><path d="M14 14.5h3"/>',
        "code": '<path d="M8.5 7 4 12l4.5 5M15.5 7 20 12l-4.5 5M13.6 5.5l-3.2 13"/>',
        "loop": '<path d="M20 11a8 8 0 0 0-14.3-4.3L4 8.5"/><path d="M4 4v4.5h4.5"/><path d="M4 13a8 8 0 0 0 14.3 4.3L20 15.5"/><path d="M20 20v-4.5h-4.5"/>',
        "graph": '<circle cx="5" cy="6.5" r="2"/><circle cx="5" cy="17.5" r="2"/><circle cx="12.5" cy="12" r="1.8"/><circle cx="19" cy="12" r="2"/><path d="M6.8 7.6 10.8 11M6.8 16.4l4-3.4M14.2 12h2.8"/>',
        "review": '<path d="M12 3.2 19 6v5.6c0 4.2-2.8 7.3-7 9.2-4.2-1.9-7-5-7-9.2V6l7-2.8Z"/><path d="m8.7 12.1 2.2 2.2 4.4-4.5"/>',
        "ship": '<path d="M20.5 3.5 3.8 10.2l6.4 2.6 2.6 6.4 7.7-15.7Z"/><path d="m10.2 12.8 4.9-4.9"/>',
    }

    def icon_svg(name: str, color: str) -> str:
        body = icons[name].replace("{c}", color)
        return (
            f'<g fill="none" stroke="{color}" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round">{body}</g>'
        )

    def card(x, y, w, h, cmd, sub, icon_name, palette, tag=None, tag_w=0, big=False):
        p = palettes[palette]
        cy = y + h / 2
        irc = 21 if big else 18
        icx = x + (46 if big else 34)
        title_size = 20.5 if big else 18
        title_x = icx + irc + (15 if big else 12)
        ty = cy - (3 if big else 2)
        sy = cy + (19 if big else 18)
        dash = ' stroke-dasharray="6 5"' if palette == "dashed" else ""
        out = [
            f'<g filter="url(#card-shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" '
            f'rx="14" fill="{p["fill"]}" stroke="{p["border"]}" stroke-width="{p["sw"]}"{dash}/></g>',
            f'<circle cx="{icx}" cy="{cy}" r="{irc}" fill="{p["icon_bg"]}"/>',
            f'<g transform="translate({icx - 12},{cy - 12})">{icon_svg(icon_name, p["icon"])}</g>',
            f'<text x="{title_x}" y="{ty}" font-family="{mono}" font-size="{title_size}" '
            f'font-weight="700" fill="#1F1E1D" letter-spacing="-0.3">{html.escape(cmd)}</text>',
            f'<text x="{title_x}" y="{sy}" font-family="{font}" font-size="{13.2 if big else 12.5}" '
            f'font-weight="{500 if big else 400}" fill="{p["sub"]}">{html.escape(sub)}</text>',
        ]
        if tag:
            if big:
                tx = x + w - tag_w - 16
                out.append(
                    f'<rect x="{tx}" y="{cy - 13}" width="{tag_w}" height="26" rx="13" '
                    f'fill="#FFF5EE" stroke="#EAC9B8" stroke-width="1"/>'
                    f'<text x="{tx + tag_w / 2}" y="{cy + 4}" text-anchor="middle" font-family="{font}" '
                    f'font-size="11.5" font-weight="600" fill="#A94E2E">{html.escape(tag)}</text>'
                )
            else:
                tx = x + w - tag_w - 12
                out.append(
                    f'<rect x="{tx}" y="{y + 10}" width="{tag_w}" height="20" rx="10" fill="#F3F1EA"/>'
                    f'<text x="{tx + tag_w / 2}" y="{y + 24}" text-anchor="middle" font-family="{font}" '
                    f'font-size="10.5" font-weight="600" fill="#7C7770">{html.escape(tag)}</text>'
                )
        return "\n  ".join(out)

    def rail(cy, num, label, color, soft, border):
        return (
            f'<rect x="34" y="{cy - 22}" width="130" height="44" rx="12" fill="{soft}" '
            f'stroke="{border}" stroke-width="1.2"/>'
            f'<circle cx="56" cy="{cy}" r="10" fill="{color}"/>'
            f'<text x="56" y="{cy + 4.2}" text-anchor="middle" font-family="{mono}" font-size="11" '
            f'font-weight="700" fill="#FFFFFF">{html.escape(num)}</text>'
            f'<text x="73" y="{cy + 4.3}" font-family="{font}" font-size="12.5" font-weight="600" '
            f'fill="#4A4641">{html.escape(label)}</text>'
        )

    def chip(x, cy, w, cmd):
        return (
            f'<rect x="{x}" y="{cy - 13}" width="{w}" height="26" rx="8" fill="#FFFFFF" '
            f'stroke="#E1DBD1" stroke-width="1.1"/>'
            f'<circle cx="{x + 14}" cy="{cy}" r="2.5" fill="#D97757"/>'
            f'<text x="{x + 24}" y="{cy + 4.2}" font-family="{mono}" font-size="12.2" '
            f'font-weight="600" fill="#4E4B46">{html.escape(cmd)}</text>'
        )

    legend_w = 164
    legend_x = 1166 - legend_w
    sc = []
    sc.append(f'''<svg width="1200" height="720" viewBox="0 0 1200 720" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Goal Workflow 5-tier pipeline">
  <defs>
    <clipPath id="frame"><rect x="0.5" y="0.5" width="1199" height="719" rx="24"/></clipPath>
    <linearGradient id="g-setup" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFCF9"/><stop offset="1" stop-color="#FBEEE3"/></linearGradient>
    <linearGradient id="g-neutral" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#FBFAF7"/></linearGradient>
    <linearGradient id="g-coral" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFCFA"/><stop offset="1" stop-color="#FDF2EA"/></linearGradient>
    <linearGradient id="g-green" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBFEFC"/><stop offset="1" stop-color="#EAF5EE"/></linearGradient>
    <linearGradient id="g-blue" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBFDFF"/><stop offset="1" stop-color="#EAF2FB"/></linearGradient>
    <radialGradient id="blob-warm" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#F6DFD1" stop-opacity="0.7"/><stop offset="1" stop-color="#F6DFD1" stop-opacity="0"/></radialGradient>
    <radialGradient id="blob-cool" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#DDEAF3" stop-opacity="0.65"/><stop offset="1" stop-color="#DDEAF3" stop-opacity="0"/></radialGradient>
    <radialGradient id="blob-sage" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#E3EFE6" stop-opacity="0.7"/><stop offset="1" stop-color="#E3EFE6" stop-opacity="0"/></radialGradient>
    <filter id="card-shadow" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="4" stdDeviation="7" flood-color="#3A2F27" flood-opacity="0.07"/></filter>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M1 1.4 9 5 1 8.6Z" fill="#A39B90"/></marker>
  </defs>
  <g clip-path="url(#frame)">
    <rect x="0.5" y="0.5" width="1199" height="719" rx="24" fill="#FDFCFA"/>
    <ellipse cx="620" cy="10" rx="500" ry="200" fill="url(#blob-warm)"/>
    <ellipse cx="1130" cy="620" rx="310" ry="230" fill="url(#blob-cool)"/>
    <ellipse cx="90" cy="640" rx="240" ry="190" fill="url(#blob-sage)"/>
  </g>
  <rect x="0.5" y="0.5" width="1199" height="719" rx="24" fill="none" stroke="#ECE6DE"/>
  <text x="36" y="34" font-family="{mono}" font-size="11" font-weight="700" letter-spacing="1.4" fill="#9A948B">{html.escape(t["meta"])}</text>
  <rect x="{legend_x}" y="18" width="{legend_w}" height="24" rx="12" fill="#F3F1EA" stroke="#E4DED5"/>
  <circle cx="{legend_x + 15}" cy="30" r="3" fill="#D97757"/>
  <text x="{legend_x + 25}" y="34" font-family="{font}" font-size="11" font-weight="600" fill="#6E6A64">{html.escape(t["legend"])}</text>
  <line x1="99" y1="106" x2="99" y2="637" stroke="#E4DED5" stroke-width="1.5" stroke-dasharray="3 6"/>''')

    # Tier 1: Setup
    sc.append("  " + card(376, 64, 592, 84, "/goal-workflow-setup", t["setup_sub"], "setup", "setup", t["setup_tag"], setup_tag_w, big=True))
    sc.append(f'  <path d="M672 148 V174" fill="none" stroke="#A39B90" stroke-width="1.6" stroke-linecap="round" marker-end="url(#arr)"/>')

    # Tier 2: Plan & Slice
    sc.append("  " + card(176, 184, 300, 96, "/prd", t["prd_sub"], "prd", "neutral"))
    sc.append("  " + card(532, 184, 280, 96, "/spec", t["spec_sub"], "spec", "dashed", t["spec_tag"], spec_tag_w))
    sc.append("  " + card(868, 184, 300, 96, "/to-issues", t["issues_sub"], "issues", "neutral"))
    sc.append('  <path d="M478 232 H524" fill="none" stroke="#A39B90" stroke-width="1.6" stroke-linecap="round" marker-end="url(#arr)"/>')
    sc.append('  <path d="M814 232 H860" fill="none" stroke="#A39B90" stroke-width="1.6" stroke-linecap="round" marker-end="url(#arr)"/>')
    sc.append('  <path d="M672 280 V306" fill="none" stroke="#A39B90" stroke-width="1.6" stroke-linecap="round" marker-end="url(#arr)"/>')

    # Tier 3: Execute
    sc.append("  " + card(176, 316, 300, 96, "/implement-it", t["impl_sub"], "code", "coral"))
    sc.append("  " + card(532, 316, 280, 96, "/loop-it", t["loop_sub"], "loop", "coral"))
    sc.append("  " + card(868, 316, 300, 96, "/graph", t["graph_sub"], "graph", "coral"))
    for cx in (504, 840):
        sc.append(
            f'  <circle cx="{cx}" cy="364" r="16" fill="#F3F1EA" stroke="#E0DBD3" stroke-width="1.1"/>'
            f'<text x="{cx}" y="368.2" text-anchor="middle" font-family="{font}" font-size="11" font-weight="600" fill="#7C7770">{html.escape(t["or"])}</text>'
        )
    sc.append('  <path d="M672 412 V429 Q672 434 664 434 H454 Q446 434 446 439 V441" fill="none" stroke="#A39B90" stroke-width="1.6" stroke-linecap="round" marker-end="url(#arr)"/>')

    # Tier 4: Review & Ship
    sc.append("  " + card(246, 448, 400, 96, "/review-it", t["review_sub"], "review", "green"))
    sc.append("  " + card(698, 448, 400, 96, "/ship-it", t["ship_sub"], "ship", "blue"))
    sc.append('  <path d="M648 496 H690" fill="none" stroke="#A39B90" stroke-width="1.6" stroke-linecap="round" marker-end="url(#arr)"/>')
    sc.append('  <path d="M898 544 V574" fill="none" stroke="#A39B90" stroke-width="1.5" stroke-dasharray="4 4" stroke-linecap="round" marker-end="url(#arr)"/>')

    # Tier 5: On-demand companions
    sc.append(f'''  <rect x="176" y="580" width="992" height="114" rx="16" fill="#F8F5EF" stroke="#DCD5CA" stroke-width="1.3" stroke-dasharray="6 5"/>
  <text x="204" y="606" font-family="{font}" font-size="12.5" font-weight="600" fill="#6E6A64">{html.escape(t["comp_head"])}</text>
  <line x1="968" y1="596" x2="968" y2="678" stroke="#DCD5CA" stroke-width="1.2" stroke-dasharray="4 4"/>
  <text x="204" y="637" font-family="{font}" font-size="12" font-weight="600" fill="#8A847C">{html.escape(t["row1_label"])}</text>
  <text x="204" y="671" font-family="{font}" font-size="12" font-weight="600" fill="#8A847C">{html.escape(t["row2_label"])}</text>
  <text x="1068" y="640" text-anchor="middle" font-family="{font}" font-size="32" font-weight="700" fill="#D97757">{sum(1 for d in SKILL_DOCS.values() if d['cat'] == 'companion')}</text>
  <text x="1068" y="662" text-anchor="middle" font-family="{font}" font-size="11" font-weight="600" fill="#8A847C">{html.escape(t["comp_stat_label"])}</text>''')

    row1 = [("/debug-it", 122), ("/verify-it", 114), ("/retro-it", 108), ("/walkthrough", 146)]
    row2 = [("/understand", 120), ("/code-to-spec", 136), ("/smell", 88), ("/refactor", 104), ("/superman", 104)]
    cx = 328
    for cmd, w in row1:
        sc.append("  " + chip(cx, 633, w, cmd))
        cx += w + 10
    cx = 328
    for cmd, w in row2:
        sc.append("  " + chip(cx, 667, w, cmd))
        cx += w + 10

    # Rail labels
    sc.append("  " + rail(106, "1", t["rail1"], "#D97757", "#FBF0E9", "#E9C7B6"))
    sc.append("  " + rail(232, "2", t["rail2"], "#7C7770", "#F4F2ED", "#E0DBD3"))
    sc.append("  " + rail(364, "3", t["rail3"], "#D97757", "#FDF2EC", "#E9C7B6"))
    sc.append("  " + rail(496, "4", t["rail4"], "#3D7A5A", "#ECF5EF", "#C6DFCE"))
    sc.append("  " + rail(637, "+", t["rail5"], "#8A847C", "#F4F1EA", "#DCD6CC"))
    sc.append("</svg>")
    return "\n".join(sc) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Exit non-zero if docs are stale")
    args = parser.parse_args()

    skills = load_canonical_skills()
    fm_map = {s: parse_frontmatter(ROOT / "skills" / s / "SKILL.md") for s in skills}

    targets: dict[Path, str] = {
        ROOT / "README.md": replace_marker_block(
            ROOT / "README.md", render_readme_tables(skills, "en")
        ),
        ROOT / "README_CN.md": replace_marker_block(
            ROOT / "README_CN.md", render_readme_tables(skills, "cn")
        ),
        ROOT / "docs" / "index_en.html": render_html_doc(skills, fm_map, "en"),
        ROOT / "docs" / "index_cn.html": render_html_doc(skills, fm_map, "cn"),
        ROOT / "docs" / "workflow_en.svg": _workflow_svg(False, standalone=True) + "\n",
        ROOT / "docs" / "workflow_cn.svg": _workflow_svg(True, standalone=True) + "\n",
        ROOT / "docs" / "quickstart-flow_cn.svg": _quickstart_flow_svg(True),
        ROOT / "docs" / "quickstart-flow_en.svg": _quickstart_flow_svg(False),
    }

    stale: list[Path] = []
    for path, content in targets.items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != content:
            stale.append(path)
            if not args.check:
                path.write_text(content, encoding="utf-8")
                print(f"updated {path.relative_to(ROOT)}")

    if args.check:
        if stale:
            for p in stale:
                print(f"STALE: {p.relative_to(ROOT)} (run python3 scripts/generate_docs.py)")
            return 1
        print(f"docs in sync ({len(targets)} files)")
    elif not stale:
        print(f"docs already up to date ({len(targets)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
