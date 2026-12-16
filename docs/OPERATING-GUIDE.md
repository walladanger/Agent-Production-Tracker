# Operating guide

Run from the source checkout. `--remote` overrides the default tracker remote and must precede the subcommand. Every state mutation operates on a fresh temporary clone, regenerates all views, commits, pushes normally, and verifies remote ancestry. A claim also confirms the exact owner/session on the latest remote revision. If the remote changed, refresh and retry. No merge or force-push is attempted by the controller.

## Worker commands

```powershell
python tracker.py list
python tracker.py show OC-002
python tracker.py claim OC-002 repo-lead session-42
python tracker.py progress OC-002 repo-lead session-42 IMPLEMENTING "Reproduced failure; regression test added"
python tracker.py progress OC-002 repo-lead session-42 TESTING "Targeted suite passed; attach actual evidence"
# Substitute actual PR, exact current 40-character SHA, and evidence. Never use placeholders in live records.
python tracker.py submit OC-002 repo-lead session-42 <PR-URL> <HEAD-SHA> <EVIDENCE>
python tracker.py claim-next repo-lead session-42
```

The commands above are examples, not claims about OpenCode results. `claim-next` selects the first eligible task in your lane, checking dependencies, owner, one active coding slot and declared scope overlap. Submitted work can await review while a worker takes a non-overlapping task. BLOCKED work remains reserved; a worker may take independent work. Commander release is needed before another worker takes it. `show` returns the complete task record as JSON. `stalled 12` reports overdue active tasks without changing ownership. `duplicates` reports declared scope overlap or shared PR references for review; it does not infer semantic similarity from source code.

GitHub Ops can report read-only work without a PR:

```powershell
python tracker.py claim-next github-ops red-01
python tracker.py report OC-M-001 github-ops red-01 <SOURCE-SHA> <SANITIZED-REPORT-EVIDENCE>
```

Maintenance work that changes files uses a normal PR submission, not `report`. Use a repository-specific worktree for code, never the controller's state branch.

## Add and refine projects

`add` accepts explicit project-prefixed ID, coordinator role, owner/repo, title, kind (`code` or `maintenance`), comma-separated dependencies (empty string for none), comma-separated declared paths/scopes, acceptance text and `--target <integration-branch>`. `allocate` accepts a project prefix and lane instead of exact ID/kind; it allocates the next free number atomically. Example:

```powershell
python tracker.py allocate RV warwick walladanger/Revline "Catalog desktop tests" github-ops "" "@inventory/tests" "Provide file and test inventory" --target main
python tracker.py refine OC-004 chatgpt "<actual/repo/path>" "<actual tests and acceptance>" "<verified branch or PR>"
```

Use actual normalized repository-relative paths for overlap detection. `@inventory/...` denotes read-only catalog work. A `*` scope reserves the entire target repository. Placeholder scope labels in imported tasks must be refined using the real code inventory before implementation. The controller does not automatically discover conflicting files from diffs. Coordinator should resolve cross-task overlaps and dependencies before releasing work. GitHub Ops may create maintenance tasks; propose coding tasks to Warwick/ChatGPT. Stable task IDs never change. For authorized lane overrides: `release <id> warwick <reason> --new-owner lead-programmer`. Use `reopen` for invalidated or regressed tasks; history is retained. Never auto-reassign on stall.

## Quality-based audit and approval

For an accidental alternative, keep both PRs and use `submit <id> <actor> <session> <PR-URL> <HEAD-SHA> <evidence> --competing`. The alternative needs its own PR. If ChatGPT produces a correction, submit it as a separate candidate. If a candidate is superseded by a newer head of the same PR, audit the new head. Every current candidate needs an audit before approval. A failed gate disqualifies regardless of numeric score.

The following is a command shape; substitute real data only:

```powershell
python tracker.py inspect-pr OC-002 <HEAD-SHA>
python tracker.py audit OC-002 chatgpt <HEAD-SHA> @scores.json pass <AUDIT-EVIDENCE>
python tracker.py approve OC-002 warwick <SELECTED-HEAD-SHA> <APPROVAL-EVIDENCE>
# Merge separately only after Warwick approval and actual GitHub protection/check verification.
python tracker.py finish OC-002 warwick <SELECTED-HEAD-SHA> <MERGE-SHA> <INTEGRATION-EVIDENCE>
```

`scores.json` must have `correctness`, `architecture`, `security`, `tests`, `performance`, `documentation` numeric 0–100. Use gate `fail` for critical defects or required check failures. For read-only maintenance, `finish` takes the verified source SHA in both SHA positions. `inspect-pr` uses authenticated `gh pr view` and returns actual head, target, state, draft status, checks, merge and review metadata; compare against the registry and re-audit on mismatch. The controller records attestations and does not automatically establish the truth of test results, merge state or independent review. Final approvals are manual. `metrics` reports assigned, active, submitted, audited, eligible and integrated counts; speed has no quality weight.

## OpenBot integration contract

Clone once on each worker's accessible filesystem. Register the role and unique session ID in each OpenBot agent's existing instructions; use its shell execution tool to invoke `python tracker.py ...`. Capture exit code 0 and JSON result as task reservation evidence. Exit 2 means BLOCKED; inspect stderr. Read-only calls: `list`, `show`, `duplicates`, `metrics`, `stalled`, `inspect-pr`. Mutations: `claim`, `claim-next`, `progress`, `submit`, `report`, `add`, `allocate`, `refine`, `release`, `reopen`, `audit`, `approve`, `finish`, each subject to role rules. Native OpenBot panel integration is a follow-up, not installed here. Do not grant a small model unrestricted shell or privileged GitHub credentials merely to use this controller.

## Fresh private registry / recovery

To initialize another empty or existing tracker repository with no `production-state` branch: `python tracker.py --remote <URL> init examples/empty.json`. For an explicitly authorized OpenCode migration, use `examples/opencode-seed.json` instead. Do not reinitialize an active state branch; the command refuses. Inspect and export the current state before recovery. If the state branch is unreachable, fail closed; do not use a local stale queue to claim jobs. Backup the branch with Git normally. Never use a force push to resolve a claim conflict.
