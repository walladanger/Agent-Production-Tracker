# Production Checklist

Generated from TASK_REGISTRY.json. Do not edit checkboxes directly; use tracker.py.

### OC-001 — Composer and CI repairs — PR #13
- [ ] Claim — unassigned · READY · lane lead-programmer
- [ ] Done
- Repository: walladanger/opencode; scope: packages/app, .github/workflows; dependencies: none
- Acceptance: Verify current composer layout, runner compatibility, browser and Rust failures; preserve coverage; record actual checks.
- Reference: Legacy OC-120; https://github.com/walladanger/opencode/pull/13; fork-ci-layout; verify paths
- Latest evidence: none

### OC-002 — Desktop dev profile race — PR #11
- [x] Claim — repo-lead · TESTING · lane repo-lead
- [ ] Done
- Repository: walladanger/opencode; scope: packages/desktop; dependencies: none
- Acceptance: Verify application identity, atomic profile clone allocation, concurrent launches and cleanup; regression tests and actual desktop checks.
- Reference: Legacy OC-110; https://github.com/walladanger/opencode/pull/11; fix/desktop-dev-profile-race; verify current paths
- Latest evidence: Implemented exit cleanup, atomic cloning with fresh dirs, stale unlocked clone pruning, and tests. Targeted tests 18 pass (rerun-each 5: 90 pass); desktop typecheck passes; prettier/oxlint/lint-changed clean. Windows desktop check verified com.walladanger.opencode.dev profile + local AUMID, 3 concurrent launches gave 2 distinct temp clones and cleanup removed both on exit.

### OC-003 — Fork CI consolidation — PR #12
- [ ] Claim — unassigned · WAITING · lane lead-programmer
- [ ] Done
- Repository: walladanger/opencode; scope: .github/workflows; dependencies: OC-001
- Acceptance: Reconcile PR #13 workflow changes first; preserve security and required code-quality coverage; do not enable unauthorized compile/release/deploy.
- Reference: Legacy OC-130; https://github.com/walladanger/opencode/pull/12; chore-fork-ci
- Latest evidence: none

### OC-004 — Subagent recovery
- [ ] Claim — unassigned · WAITING · lane repo-lead
- [ ] Done
- Repository: walladanger/opencode; scope: @pending/subagent-recovery; dependencies: OC-M-001
- Acceptance: Confirm branch/PR, refine actual paths; test failures, cancellation, restart and recovery.
- Reference: Legacy OC-210; exact branch to verify
- Latest evidence: none

### OC-005 — Durable subagent links
- [ ] Claim — unassigned · WAITING · lane lead-programmer
- [ ] Done
- Repository: walladanger/opencode; scope: @pending/subagent-links; dependencies: OC-M-001, OC-004
- Acceptance: Refine actual paths; verify persistence, restart and stale link recovery; avoid duplicate recovery code.
- Reference: Legacy OC-220; exact branch to verify
- Latest evidence: none

### OC-006 — Background agent restart and recovery
- [ ] Claim — unassigned · WAITING · lane repo-lead
- [ ] Done
- Repository: walladanger/opencode; scope: @pending/background-recovery; dependencies: OC-M-001, OC-004
- Acceptance: Refine actual paths and branch; test checkpoint, restart, cancel, cleanup and recovery.
- Reference: Legacy OC-230; exact branch to verify
- Latest evidence: none

### OC-007 — Context budgeting
- [ ] Claim — unassigned · WAITING · lane lead-programmer
- [ ] Done
- Repository: walladanger/opencode; scope: @pending/context; dependencies: OC-M-001
- Acceptance: Refine actual paths; verify limits, overflow, compaction and regression coverage.
- Reference: Legacy OC-240; exact branch to verify
- Latest evidence: none

### OC-008 — Right-pane subagent interface
- [ ] Claim — unassigned · WAITING · lane repo-lead
- [ ] Done
- Repository: walladanger/opencode; scope: @pending/right-pane; dependencies: OC-M-001, OC-001
- Acceptance: Refine actual paths; verify layout, switching, state, and existing UI appearance.
- Reference: Legacy OC-250; exact branch to verify
- Latest evidence: none
