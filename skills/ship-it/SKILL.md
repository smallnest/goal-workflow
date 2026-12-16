---
name: ship-it
description: Code commit, PR/MR creation, merge, and issue closure workflow via GitHub CLI (gh) or GitLab CLI (glab, including self-hosted GitLab). Triggers after a goal (GitHub/GitLab Issue) implementation is complete — commit code, push branch, create PR/MR, merge, then close the issue. Use when the user says "提交代码", "commit and merge", "创建PR", "合入", "关闭issue", "ship-it", or when a goal implementation is done and code needs to be shipped.
allowed-tools:
  - Bash(git:*)
  - Bash(gh:*)
  - Bash(glab:*)
---

# After-Goal: 代码提交、PR/MR 合入、Issue 关闭工作流（GitHub / GitLab）

完成 GitHub 或 GitLab（含自建实例）Issue 实现后的标准收尾流程：提交代码 → 推送分支 → 创建 PR/MR → 合入 → 关闭 Issue。GitLab 的 Merge Request（MR）对应 GitHub 的 PR，步骤一一对应。

## 前置条件

- 当前 git 仓库有已实现的代码变更
- 已知 Issue 编号（如 `#42`）
- 选了平台 CLI 并已登录：
  - GitHub：`gh auth status`
  - GitLab（托管或自建）：`glab auth status`；自建实例先 `glab auth login --hostname {host}`，命令可加 `--hostname {host}` 或设 `GITLAB_HOST={host}`

## 平台探测

先确定当前仓库托管在哪个平台，再选对应 CLI：

```bash
git remote get-url origin
```

- 主机名是 `github.com` → **GitHub**，用 `gh`
- 主机名是 `gitlab.com` 或其他自建 GitLab（如 `gitlab.example.com`）→ **GitLab**，用 `glab`，自建实例把 `{host}` 换成实际主机名
- 判断不了 → 询问用户，不要猜

下文 GitHub 用 `gh`，GitLab 用 `glab`；每个步骤的对应命令写在 GitHub 命令之后。Issue / MR 编号两种平台都用 `#N`。

## 工作流

### Step 1: 提交代码

```bash
# 1a. 检查变更状态
git status
git diff --stat HEAD

# 1b. 暂存本次 Issue 相关的文件（不要 add 不相关的文件）
git add <files related to this issue>

# 1c. 提交，commit message 关联 Issue
git commit -m "$(cat <<'EOF'
{简要描述} (#issue-number)

{可选的详细说明}
EOF
)"
```

**关键规则：**
- commit message 中包含 `#issue-number` 以关联 Issue
- 只暂存当前 Issue 相关的文件，不要混入其他变更

### Step 2: 推送分支

```bash
# 如果还在 main/master 上，先创建功能分支
git checkout -b {branch-name}  # 如已在功能分支则跳过

# 推送到远程
git push -u origin {branch-name}
```

分支命名建议：`feat/issue-42-short-desc` 或 `fix/issue-42-short-desc`

### Step 3: 创建 PR

```bash
gh pr create \
  --title "{简要描述}" \
  --body "$(cat <<'EOF'
## Summary
- 实现内容概述（复杂改动可附精简结构图、调用树、目录 diff 或 Mermaid 时序图，避免大段废话）

Closes #{issue-number}

## Evidence（行为变更 / Bug 修复推荐填写）
- **Before:** {修改前的失败测试输出、报错或截图}
- **After:** {修改后的通过测试输出或截图}

## Merge Danger（非微小改动推荐填写）
- **Door:** Two-way（可低成本回滚） / One-way（含不可逆数据迁移、破坏性 API/Schema 变更）
- **Blast Radius:** {影响范围，如 Isolated / Module / Cross-service / Public API，及潜在风险点}

## Test plan
- [ ] 测试项 1
- [ ] 测试项 2
EOF
)"
```

GitLab（含自建实例）对应命令：

```bash
glab mr create \
  --title "{简要描述}" \
  --description "$(cat <<'EOF'
<与上面相同的 body，含 Closes #{issue-number}>
EOF
)" \
  --source-branch {branch-name} \
  --target-branch main
```

**关键规则：**
- PR/MR body 中写 `Closes #N` 或 `Fixes #N`，合入后 GitHub / GitLab 自动关闭 Issue
- GitLab 用 `--description` 传 body，`glab mr create` 默认从当前分支创建，默认目标是默认分支
- title 简洁，不超过 70 字符
- **`Summary` 用最小可视化说清重点：** 按改动类型选择最直观的表达（简单改动 2–3 条 bullet；流程变更用调用树；结构重整用精简文件树 diff；跨模块交互用 Mermaid），切忌堆砌空洞文字
- **`Evidence` 与 `Merge Danger` 按需精简：** Bug 修复、UI 改动、数据迁移或公共接口变更务必写清 Before/After 实证与单向/双向门风险；纯文档或极小改动可省略这两个可选段落，避免形式主义

### Step 4: 合入 PR

```bash
# 4a. 查看 PR 状态（确认 checks 通过）
gh pr checks

# 4b. 合入（默认 merge commit，可选 --squash 或 --rebase）
gh pr merge --squash --delete-branch
```

GitLab（含自建实例）对应命令：

```bash
# 4a. 查看 MR 的 pipeline / 检查状态
glab mr view {mr-number} --web
# 4b. 合入；--remove-source-branch 删除源分支
glab mr merge {mr-number} --squash --remove-source-branch
# 也可用 --merge（普通 merge）或 --rebase 变基；--yes 跳过交互确认
```

**参数说明：**
- `--squash`: 压缩为单个 commit 合入（推荐）
- `--rebase`: rebase 合入
- `--merge`: 普通 merge commit
- `--delete-branch`（GitHub）/ `--remove-source-branch`（GitLab）: 合入后删除远程分支

### Step 5: 添加实现总结评论

PR 合入 / Issue 关闭时，始终在 Issue 上添加实现总结评论，方便后续直接从 Issue 回溯设计决策与代码变更。

按以下四类结构组织总结内容：**Design Decisions（设计决策）**、**Deviations（偏离）**、**Tradeoffs（权衡）**、**Open Questions（待确认）**。某一类无内容时写 `None` 并简要说明。

```bash
# GitHub
gh issue comment {issue-number} --body "$(cat <<'EOF'
## 实现总结

**核心变更**
- {从 PR body Summary 提取的实现摘要，3-5 条 bullet}

**实现亮点（Highlights）**
- {值得强调的技术亮点：性能优化、优雅设计、复用抽象、关键测试覆盖等}，或 None

**设计决策（Design Decisions）**
- {spec 模糊/未定处所做的选择及理由}，或 None

**偏离（Deviations）**
- {有意偏离 spec 之处：spec 怎么说 → 实际怎么做 → 为什么}，或 None

**权衡（Tradeoffs）**
- {考虑过的备选方案及最终选择的原因}，或 None

**待确认（Open Questions）**
- {需用户确认的假设或后续跟进项}，或 None

---
- **PR/MR**: #{pr-number 或 mr-number}
- **Commit**: {hash}
EOF
)"
```

GitLab（含自建实例）对应命令（`glab issue note` 即给 Issue 加评论）：

```bash
# GitLab
glab issue note {issue-number} --message "$(cat <<'EOF'
<与上面相同的评论内容，PR 改为 MR>
EOF
)"
```

**关键规则：**
- 无论是 auto-close 还是手动 close，都必须添加此评论
- 覆盖四类结构（设计决策 / 偏离 / 权衡 / 待确认）；某类无内容写 `None`
- 「实现亮点」提炼本次实现最值得关注的技术点（性能、设计、复用、测试等），无则写 `None`
- 核心变更从 PR body 的 Summary 部分提取，保持简洁（3-5 条 bullet）
- 附加 PR 编号和 commit hash，方便直接跳转

### Step 6: 手动关闭 Issue（仅当未自动关闭时）

如果 PR body 中已写 `Closes #N`，合入后 Issue 会自动关闭，跳过此步。否则手动关闭：

```bash
# GitHub
gh issue close {issue-number} --reason completed
# GitLab
glab issue close {issue-number}
```

## 错误处理

| 场景 | 处理方式 |
|------|---------|
| `gh pr checks` / GitLab pipeline 有失败项 | 查看失败原因，修复后追加 commit 推送 |
| PR/MR 有 merge conflict | `git fetch origin main && git rebase origin/main`，解决冲突后 force push |
| `gh pr merge` / `glab mr merge` 被 branch protection 阻止 | 确认 required reviews 已满足，或请 reviewer approve |
| Issue 合入后未自动关闭 | 确认 PR/MR body 包含 `Closes #N`，或执行 Step 6 手动关闭（`gh issue close` / `glab issue close`） |
| 自建 GitLab 认证失败 | `glab auth status --hostname {host}`；未登录则 `glab auth login --hostname {host}` |

## 完整示例

```bash
# 创建分支并提交
git checkout -b feat/issue-42-case-model
git add cases/case.go cases/case_test.go
git commit -m "$(cat <<'EOF'
Add Case data model and Markdown read/write (#42)

Define Case struct with YAML frontmatter + Markdown body
serialization. Provide WriteCase/ReadCase/ListCases/UpdateCase.
EOF
)"

# 推送
git push -u origin feat/issue-42-case-model

# 创建 PR
gh pr create \
  --title "Add Case data model and Markdown read/write" \
  --body "$(cat <<'EOF'
## Summary
- Define Case struct with YAML frontmatter + Markdown body
- Implement WriteCase/ReadCase/ListCases/UpdateCase functions
- Add comprehensive test coverage

Closes #42

## Evidence
- **Before:** No Case persistence layer (`go test ./cases/...` had 0 tests)
- **After:** `go test -race ./cases/...` — 12/12 tests pass

## Merge Danger
- **Door:** Two-way (new additive package, no existing callers or schema mutated)
- **Blast Radius:** Isolated (`cases/` package only)

## Test plan
- [x] Unit tests pass
- [x] go vet / lint clean
EOF
)"

# 确认 checks 通过后合入
gh pr checks
gh pr merge --squash --delete-branch

# 添加实现总结评论
gh issue comment 42 --body "$(cat <<'EOF'
## 实现总结

**核心变更**
- Define Case struct with YAML frontmatter + Markdown body
- Implement WriteCase/ReadCase/ListCases/UpdateCase

**实现亮点（Highlights）**
- 单文件自包含存储，读写无需外部索引，测试覆盖率 100%

**设计决策（Design Decisions）**
- Markdown body 与 YAML frontmatter 分离存储，便于人工编辑与 diff

**偏离（Deviations）**
- None — 实现与 spec 一致

**权衡（Tradeoffs）**
- 选用 frontmatter 而非独立 JSON 元数据：单文件自包含，牺牲了少量解析性能

**待确认（Open Questions）**
- None

---
- **PR**: #43
- **Commit**: abc1234
EOF
)"

# 切回主分支
git checkout main
git pull

# 切回主分支
git checkout main
git pull
```

## GitLab 完整示例（含自建实例）

与上面 GitHub 示例等价的流程；自建实例先 `glab auth login --hostname gitlab.example.com`，或在每条命令后加 `--hostname gitlab.example.com`。

```bash
# 分支与提交同 GitHub 示例
git checkout -b feat/issue-42-case-model
git add cases/case.go cases/case_test.go
git commit -m "Add Case data model and Markdown read/write (#42)"

# 推送
git push -u origin feat/issue-42-case-model

# 创建 MR
glab mr create \
  --title "Add Case data model and Markdown read/write" \
  --description "$(cat <<'EOF'
## Summary
- Define Case struct with YAML frontmatter + Markdown body
- Implement WriteCase/ReadCase/ListCases/UpdateCase functions

Closes #42

## Test plan
- [x] Unit tests pass
- [x] go vet / lint clean
EOF
)" \
  --source-branch feat/issue-42-case-model \
  --target-branch main

# 确认 pipeline 通过后合入
glab mr merge --squash --remove-source-branch --yes

# 在 Issue 上添加实现总结评论
glab issue note 42 --message "$(cat <<'EOF'
## 实现总结

**核心变更**
- Define Case struct with YAML frontmatter + Markdown body
- Implement WriteCase/ReadCase/ListCases/UpdateCase

**设计决策（Design Decisions）**
- Markdown body 与 YAML frontmatter 分离存储，便于人工编辑与 diff

**偏离（Deviations）**
- None

**权衡（Tradeoffs）**
- 选用 frontmatter 而非独立 JSON 元数据

**待确认（Open Questions）**
- None

---
- **MR**: #43
- **Commit**: abc1234
EOF
)"

# 切回主分支
git checkout main
git pull
```
