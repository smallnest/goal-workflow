# Walkthrough Template

````markdown
# Walkthrough — <Feature / Issue Title>

> Phase 2 walkthrough artifact · generated <YYYY-MM-DD> · <branch / repos>

## Change Summary

### 先说人话：这次到底改了什么

<2–4 sentences with ZERO code identifiers: what users/callers saw before vs. after.>

| | 改之前 | 改之后 |
|---|---|---|
| <User-visible behavior> | <old behavior> | <new behavior> |

<2–3 plain-language reasons why, and what the reader must do differently if anything.>

### 术语表 *(omit if no internal jargon)*

| 文中说法 | 说人话 |
|---|---|
| `<identifier / domain term>` | <plain meaning> |

### 技术摘要

- <What was built/refactored/removed>
- <Key modules, APIs, data structures>
- <Requirement satisfied — Issue / PRD / SPEC link>

## Verification Steps

### Terminal commands & unit tests

```bash
<exact command, including any workaround>
```
```text
<actual output — pass counts, ok lines>
```

**Provenance:** `<已实测 / 代码推断 / 未验证>` — <per-claim note; state missing local services if unverified>

| Failing suite case *(if base suite red)* | Last-touching commit | Ancestor of base? | In this branch? |
|---|---|---|---|
| `<test>` | `<sha> <date>` | Yes / No | Yes / No |

### Automated browser testing *(or N/A)*

| # | Scenario | Action | Observed result | Status |
|---|---|---|---|---|
| 1 | <demo step> | <clicks / inputs> | <what happened> | ✅ / ❌ |

### Acceptance Evidence Index

| Requirement / AC | Check or demo | Evidence (`已实测` / `代码推断` / `未验证`) | Artifact / output |
|---|---|---|---|
| `<FR-001 / AC-01>` | `<exact command or journey>` | `<provenance + result>` | `<path, command output, screenshot>` |

## Visual Proof

![<caption >](data:image/png;base64,<base64>)
*(Or: `None — backend/CLI only`)*

## Review Gate

```text
<git status / git diff --stat HEAD / git diff --name-status output>
```

### High-risk notes & Deploy-order prerequisites
- **What to apply:** `<migration/flag/config>` — **How:** `<manual vs automatic>` — **If order is wrong:** `<exact blast radius>`

### Draft PR
<Summary / Evidence / Merge Danger / Test plan / Refs #N>

### Merge checklist
- [ ] Build, lint, and tests pass (evidence above)
- [ ] Review pass complete (`/review-it`)
- [ ] Every claim labeled `已实测` / `代码推断` / `未验证`
- [ ] Broader red tests traced by commit hash (if any)
- [ ] Deploy-order prerequisites + blast radius documented (if applicable)
- [ ] `.html` rendered and matches latest `.md`
````
