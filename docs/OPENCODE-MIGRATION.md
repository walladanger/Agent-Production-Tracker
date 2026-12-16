# OpenCode initial production queue

The old tracker at `walladanger/opencode:production-tracker/PRODUCTION-CHECKLIST.md` was inspected on December 16, 2026. Eleven tasks were unclaimed and unverified. This seed preserves their scope but changes the numeric allocation to parity lanes. It does not assert that any PR is still failing or that any feature branch remains unmerged. Refresh GitHub before execution. The old branch is a historical record, not a second reservation authority once the team switches.

| Previous ID | Central ID | Lane | Target |
|---|---|---|---|
| OC-010 | OC-M-001 | Maintenance | Active branch/PR inventory |
| OC-110 | OC-002 | Even | PR #11 desktop profile race |
| OC-120 | OC-001 | Odd | PR #13 composer/CI |
| OC-130 | OC-003 | Odd | PR #12 CI consolidation; follows overlapping #13 |
| OC-210 | OC-004 | Even | Subagent recovery |
| OC-220 | OC-005 | Odd | Durable links; follow recovery |
| OC-230 | OC-006 | Even | Background restart/recovery |
| OC-240 | OC-007 | Odd | Context budgeting |
| OC-250 | OC-008 | Even | Right-pane interface; follows overlapping composer |
| OC-300 | OC-M-002 | Maintenance | Remaining branches/PR catalog and split into scoped tasks |
| OC-400 | OC-M-003 | Maintenance support | Final audit logistics; actual independent audit per candidate by ChatGPT |

Initial target is `dev`. Maintenance tasks catalog dependencies, tests and logs in addition to the original queue. Inventory/feature scope must be verified; use actual paths and branch/PR references before implementation. The original tracker will not be merged into application code. PR #11 and #13 are independent initial assignments, #12 waits for #13 integration to prevent overlapping workflow edits. ChatGPT audits and Warwick authorizes integration. A read-only maintenance report can be verified without a merge. Feature work remains pending, not falsely marked DONE.
