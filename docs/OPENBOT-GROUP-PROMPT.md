# Copy into GitHub Triage group

@Repo Lead @Lead Programmer @Github Ops

The authoritative production system is now https://github.com/walladanger/Agent-Production-Tracker. Read its README, AGENTS.md and docs/OPERATING-GUIDE.md. Clone it to a separate directory and use `python tracker.py list` before coding. Do not claim work in the old OpenCode checklist. Use your actual role string and a unique persistent session ID.

Repo Lead: `python tracker.py claim-next repo-lead <session>`; implement even tasks. Lead Programmer: `python tracker.py claim-next lead-programmer <session>`; implement odd tasks. Both are equal full-time coding agents. GitHub Ops: `python tracker.py claim-next github-ops <session>`; handle M-series inventory, logs, cataloging, tests, maintenance and evidence. Do not alter core code or security settings. Each coder uses a separate target repository worktree. Confirm a remote claim before starting; if rejected, refresh and claim a different eligible task. Do not force-push.

First assignments in OpenCode: Repo Lead OC-002 (PR #11 desktop profile race); Lead Programmer OC-001 (PR #13 composer/CI); GitHub Ops OC-M-001 (branch/PR/check inventory). Verify current state and exact SHAs. Scope and dependencies for subsequent branches must be confirmed from inventory. Preserve automatic security and code-quality checks; no automatic compilation, release or deployment without Warwick approval.

Use `progress`, `submit` or `report` to update the queue. Continue to the next independent task after submitting. If two implementations already exist, preserve both on separate PRs and register the alternative with `submit --competing`. Do not discard an implementation because it arrived later. ChatGPT will compare both based on correctness, architecture, security, tests, performance and documentation; speed counts zero. Send the actual PR URLs, commit SHAs, test commands/results, and risks to Warwick in the group for final audit. No merge until Warwick approves. GitHub Ops should report blockers and candidate duplication without attempting complex fixes.

The JSON registry is authoritative. Markdown checkboxes are generated views; do not edit them manually. Verify your successful claim and report the task ID and session to the group. If you cannot access the central repository or the CLI, report BLOCKED rather than doing uncoordinated work. Start production.
