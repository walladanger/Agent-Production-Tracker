# Maintenance Checklist

Generated from TASK_REGISTRY.json. Do not edit checkboxes directly; use tracker.py.

### OC-M-001 — Active branch and PR inventory
- [x] Claim — github-ops · CLAIMED · lane github-ops
- [ ] Done
- Repository: walladanger/opencode; scope: @inventory/branches; dependencies: none
- Acceptance: Fetch current dev SHA, active branches, PRs, checks, conflicts and reviews; classify inherited/duplicate work, record exact candidate branch and path scopes; supply scoped coding tasks for approval.
- Reference: Legacy OC-010; read-only inventory
- Latest evidence: none

### OC-M-002 — Remaining branch and missing PR catalog
- [ ] Claim — unassigned · WAITING · lane github-ops
- [ ] Done
- Repository: walladanger/opencode; scope: @inventory/missing-prs; dependencies: OC-M-001
- Acceptance: Identify meaningful unmerged branches lacking PRs; propose one scoped coding task per branch; do not open redundant upstream PRs.
- Reference: Legacy OC-300; report to commander
- Latest evidence: none

### OC-M-003 — Final audit logistics and evidence catalog
- [ ] Claim — unassigned · READY · lane github-ops
- [ ] Done
- Repository: walladanger/opencode; scope: @inventory/audit; dependencies: none
- Acceptance: Gather actual PR URLs, exact SHAs, check results, test evidence and outstanding findings; route to ChatGPT; never mark independent audit as performed by GitHub Ops.
- Reference: Legacy OC-400; repeat with new numbered maintenance tasks as needed
- Latest evidence: none

### OC-M-004 — Dependency and license inventory
- [ ] Claim — unassigned · READY · lane github-ops
- [ ] Done
- Repository: walladanger/opencode; scope: @inventory/deps; dependencies: none
- Acceptance: Catalog manifests, lockfiles and versions; report potential outdated or risky dependencies without changing production dependencies.
- Reference: New maintenance queue
- Latest evidence: none

### OC-M-005 — Test and diagnostic catalog
- [ ] Claim — unassigned · READY · lane github-ops
- [ ] Done
- Repository: walladanger/opencode; scope: @inventory/tests; dependencies: none
- Acceptance: Catalog existing test commands, coverage areas and CI failures; run only authorized existing checks; record exit codes.
- Reference: New maintenance queue
- Latest evidence: none

### OC-M-006 — Documentation and coding standards inventory
- [ ] Claim — unassigned · READY · lane github-ops
- [ ] Done
- Repository: walladanger/opencode; scope: @inventory/docs; dependencies: none
- Acceptance: Catalog documentation gaps, existing lint commands and repeated code candidates; report only unless a documentation PR is assigned.
- Reference: New maintenance queue
- Latest evidence: none
