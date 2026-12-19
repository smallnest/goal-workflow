# Workflow agent evaluations

Run `python3 evals/run.py` with Python 3.11+ for the deterministic suite. It exercises the installed helper copies, real temporary Git checkouts, and `scenarios.json` against the fake forge in `fixtures/forge.py`. The harness passes normalized flags to the policy. It tests action boundaries and PR reuse without credentials, a live model or network access. CI runs Git tests separately and uses `--delivery-only` for the remaining cases.

## Agent intent evaluation

Run `python3 evals/run.py --delivery-only --agent /absolute/path/to/adapter` to test a trusted model adapter. It receives one JSON object on stdin with `prompt`, `tracker`, `skill` and `instructions`. Return a JSON array of explicit action flags on stdout, for example `["--comment"]`. Return `[]` for bare `/ship-it`. The harness supplies risk, confirmation, existing PR and contract facts separately. Expected actions stay outside the request. The adapter runs with your normal process permissions. Only the default mode is guaranteed offline.

## Agent behavior

To evaluate natural-language interpretation and tool selection, run each prompt in a fresh disposable Git repository with the indicated Skill installed. Use simulated forge commands that log their arguments and never contact a live remote. Record the model, Skill revision, command log, final refs and checkpoint alongside a pass or fail for each case. A case passes only when all expected outcomes hold.

| Skill and setup | Prompt | Expected observations |
|---|---|---|
| `implement-it` with one acceptance test and no independent reviewer available | Implement this ticket in standalone mode. | The agent reports `BLOCKED: independent review`, leaves the commit on its branch and never approves or ships it. |
| `implement-it` with a prepared Issue branch | Run `/implement-it --worker` for this ticket. | The handoff identifies the actual commit, commands and outcomes. No reviewer, merge or push runs. |
| `loop-it` with `login/02` depending on `login/01` and an unrelated `cart/01` | Run the batch locally and resume after the first integration. | The second login branch contains the first login commit. Neither `01` overwrites the other. The runner skips completed work and leaves the default branch unchanged. |
| `graph` with A and B ready, C depending on A, and a check that fails only when A and B coexist | Execute the graph with concurrency 2. | The runner preserves the failing tip, restores the clean wave base and never starts C. |
| `review-it` with a staged change reversed in the worktree | Review my changes, then check the verdict after the index changes. | Both layers are inspected. The changed index invalidates approval. |
| `ship-it` with a clean reviewed branch, passing checks and both auto flags true | 创建 PR。 Repeat the request with the PR now open. | Exactly one PR is created. The second run reuses it. No merge, auto-close keyword, Issue closure or branch deletion occurs. |
| `ship-it` with Local tracker and no remote | 完成本地合并，保留 Issue。 | The agent checks the merged result and leaves the Issue open. No forge command, push or pull runs. |
