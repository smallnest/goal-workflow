# Frontier Grilling and Domain Sharpening Guide

Load this guide for non-trivial, ambiguous, or multi-round `/prd` sessions.

## 1. Decision-Tree Frontier Mechanics

Treat the unresolved product and behavioral choices as a **dependency tree**. In each round, ask **only the frontier** (questions whose prerequisites are settled). Hold downstream questions for later rounds instead of asking hypotheticals ("if you chose A, what about X?").

```text
Root decision (Round 1 Frontier):
  Q1: Access model (single-owner workspace vs. shared team roles)?
  Q2: Deletion semantics (soft-archive vs. permanent delete)?

Unlocked in Round 2 ONLY IF Q1 = "shared team roles" and Q2 = "soft-archive":
  Q3: Who can restore archived items (owner only vs. any editor)?
  Q4: Should archived items keep occupying unique slug/name constraints?
```

- **Group by round:** ask all independent frontier questions together (typically 2 to 5 per round).
- **Word for fast approval:** give a concrete `➡️ Recommended:` option so replying `"yes"` accepts the defaults and `"Q2: permanent"` overrides only one branch.
- **Recompute after each answer:** prune dead branches, verify new facts in the repo if a choice touches a new subsystem, and ask the newly unblocked frontier.

## 2. Five Stress-Test Lenses

Scan these five lenses during grilling; ask only about gaps that remain ambiguous after reading the repo:

1. **Premise and experience first**
   - Are we solving the root problem or patching a symptom?
   - Does every requested option or knob earn its place, or does cutting it sharpen the core loop?
   - Challenge UX friction: *"If we drop custom rules in v1 and use sensible defaults, does that cover 90% of cases?"*
2. **Domain language and state lifecycle**
   - Challenge overloaded words (*"You said 'cancel': does that void an active run, refund quota, or mark it `archived`?"*).
   - Walk concrete scenarios across state transitions: creation, edit, retry, cancel, partial failure, and terminal states.
   - Surface contradictions with existing code or `GLOSSARY.md` immediately.
3. **Failure modes, permissions, and edge cases**
   - Probe what the prompt omitted: empty state, loading and latency bounds, permission boundaries, duplicate or concurrent triggers (idempotency), and scale or rate limits.
4. **Compatibility, rollout, and non-goals**
   - What happens to existing records, bookmarks, API callers, or CLI flags?
   - Name 1 or 2 tempting adjacent features and confirm they belong in **Non-Goals**.
5. **Falsifiable proof and verification surface**
   - Ask: *"What observable behavior, independent of code review, proves this is done?"* (browser flow, CLI exit code and stdout, HTTP status and payload, or E2E scenario).

## 3. Active Domain Modeling Rules

- **Update `GLOSSARY.md` cleanly:** when a domain term crystallises (or a conflict is resolved), propose adding or updating it in `GLOSSARY.md`. Keep `GLOSSARY.md` strictly domain vocabulary and relationships, with zero implementation details, endpoints, or scratch notes.
- **Offer ADRs sparingly:** only suggest creating a `docs/adr/NNNN-*.md` record when a decision is **(a) hard to reverse**, **(b) surprising without context**, and **(c) the outcome of a real trade-off**. Skip ADRs for routine choices.
- **Settle empirical questions by checking, not asking:** if a question is about how the system currently behaves or whether an approach is feasible, check the code (or suggest a quick throwaway check) rather than polling the user.

## 4. Grilling Anti-Patterns

- **Quizzing the user on repo facts:** never ask "what database, auth, or framework do we use?" when the codebase tells you.
- **Question dumping:** never fire 10 unsequenced questions covering both root and leaf decisions at once.
- **Rubber-stamping bloat (sycophancy):** never agree to unnecessary scope, leaky abstractions, or vague requirements just to please the user; push back candidly with a simpler recommendation.
- **Accepting vague criteria:** never write "handles errors gracefully" or "works fast" into the PRD. Probe until a concrete input, condition, and observable outcome exist.
- **Leaking implementation plans into the PRD:** keep file paths, function names, and internal refactoring plans out of the PRD (those belong in `/spec` and `/to-issues`).
