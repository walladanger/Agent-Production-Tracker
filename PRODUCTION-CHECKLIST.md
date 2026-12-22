# Production Checklist

Generated from TASK_REGISTRY.json. Do not edit checkboxes directly; use tracker.py.

### LA-001 — Add headless launch validation
- [x] Claim — lead-programmer · Qwen4-35B-A3B Q4_K_M · Unsloth MCP stdio / coder0 · la-1222-gpu0 · 2026-12-22T12:13:05+00:00 · DONE · lead-programmer
- [x] Lead completion — chatgpt · ChatGPT · Codex · la-1222-review · 2026-12-22T12:17:29+00:00
- Repository walladanger/llamAmpere · main · desktop-cli/LaunchOptions.cs · Requires none
Implement a dependency-free C# LaunchOptions record and parser for --server, --model, --gpus, --context, --port and --help. Reject missing values, duplicate switches, invalid GPU lists and out-of-range numbers. Preserve quoted paths. Test spaces, single/paired cards and bad ports.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Qwen4 Q4 coder0 supplied the parser. Lead corrected validation and verified the compiled parser. No security findings. PR #4 awaits owner merge. CLI integration follows.

### LA-002 — Create the Atomic desktop theme
- [x] Claim — repo-lead · Qwen4-35B-A3B Q4_K_M · Unsloth MCP stdio / coder1 · la-1222-gpu1 · 2026-12-22T12:13:05+00:00 · DONE · repo-lead
- [x] Lead completion — chatgpt · ChatGPT · Codex · la-1222-review · 2026-12-22T12:23:32+00:00
- Repository walladanger/llamAmpere · main · desktop/AtomicTheme.xaml · Requires none
Build a standalone WPF ResourceDictionary with keyed window, card, pill, badge and keyboard focus styles. Follow Atomic ink surfaces and one blue accent with restrained shadcn spacing and separators. Verify all resources resolve, contrast and high DPI.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Qwen4 coder1 WPF theme compiled and all styles instantiated. Check physical DPI and focus contrast again during LA-014.

### LA-003 — Wire the CLI entry point
- [x] Claim — lead-programmer · Qwen4-35B-A3B Q4_K_M · Unsloth MCP stdio / coder0 · la-1222-gpu0 · 2026-12-22T12:17:29+00:00 · REVIEW · lead-programmer
- [ ] Lead completion — pending
- Repository walladanger/llamAmpere · main · desktop-cli/Program.cs, desktop-cli/llamAmpere.Cli.csproj · Requires LA-001
Link the reviewed Engine and parser into a console application. Support start, Ctrl+C and health errors without opening WPF. Test help, nonzero exit on invalid input and owned-process cleanup.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Qwen4 coder0 CLI builds. Help, invalid switch and missing executable checked. Live Ctrl+C shutdown pending LA-015.

### LA-004 — Show live card and job telemetry
- [x] Claim — repo-lead · Qwen4-35B-A3B Q4_K_M · Unsloth MCP stdio / coder1 · la-1222-gpu1 · 2026-12-22T12:17:29+00:00 · DONE · repo-lead
- [x] Lead completion — chatgpt · ChatGPT · Codex · la-1222-review · 2026-12-22T12:23:32+00:00
- Repository walladanger/llamAmpere · main · desktop/GpuSampler.cs, desktop/GpuPanel.cs · Requires none
Read nvidia-smi using invariant culture and bounded cancellation. Match jobs by UUID, label model, process ID, current task and last update. Render VRAM, GPU activity, watts, temperature and missing values. Test idle, stopped and stale workers.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Qwen4 coder1 telemetry component compiled. Reviewed UUID input, cancellation and missing telemetry fallback. Host attribution and stale state integration follow in LA-005 and LA-014.

### LA-005 — Review the Windows desktop baseline
- [x] Claim — lead-programmer · Qwen4-35B-A3B Q4_K_M · Unsloth MCP stdio / coder0 · la-1222-gpu0 · 2026-12-22T12:23:32+00:00 · DONE · lead-programmer
- [x] Lead completion — chatgpt · ChatGPT · Codex · la-1222-review · 2026-12-22T12:30:26+00:00
- Repository walladanger/llamAmpere · main · desktop/Engine.cs, desktop/MainWindow.cs, desktop/AmpereDesktop.csproj, common/peg-parser.h, desktop-tests · Requires LA-002, LA-004
Port the existing local preview, review the parser compatibility change, and wire the theme and GPU panel. Verify loopback-only operation, profile loading, file selectors and process ownership. Build Release and run argument regression tests.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Qwen4 coder0 host integration corrected by lead. Release and argument regression passed. Preview uses loopback and per-process key. Physical desktop behavior and CUDA pending release gates.

### LA-006 — Prepare application and terminal icons
- [x] Claim — repo-lead · Qwen4-35B-A3B Q4_K_M · Unsloth MCP stdio / coder1 · la-1222-gpu1 · 2026-12-22T12:23:32+00:00 · DONE · repo-lead
- [x] Lead completion — chatgpt · ChatGPT · Codex · la-1222-review · 2026-12-22T12:30:26+00:00
- Repository walladanger/llamAmpere · main · desktop/Assets, desktop/Create-Desktop-Shortcut.ps1 · Requires none
Create distinct original GUI and terminal icons in ICO format, including 16, 32, 48 and 256 px. Create two user desktop links, preserve unrelated shortcuts and ensure the CLI opens in a usable console. Inspect icon headers and link targets.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Qwen4 coder1 icon writer and shortcuts reviewed and corrected by lead. Both staged targets, cmd arguments and 4 sizes verified. Sandbox denied desktop placement. Use Install-Shortcuts.cmd from Release checkout.

### LA-007 — Validate independent model servers
- [x] Claim — lead-programmer · Qwen4-35B-A3B Q4_K_M · Unsloth MCP stdio / coder0 · la-1222-gpu0 · 2026-12-22T12:30:26+00:00 · CLAIMED · lead-programmer
- [ ] Lead completion — pending
- Repository walladanger/llamAmpere · main · desktop/SessionPool.cs · Requires LA-005
Reserve GPUs and ports atomically across three instances. Reject overlaps with paired mode, handle startup failures and release reservations when processes exit. Exercise collisions and independent shutdown using test doubles.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Awaiting evidence

### LA-008 — Build the model library
- [x] Claim — repo-lead · Qwen4-35B-A3B Q4_K_M · Unsloth MCP stdio / coder1 · la-1222-gpu1 · 2026-12-22T12:30:26+00:00 · CLAIMED · repo-lead
- [ ] Lead completion — pending
- Repository walladanger/llamAmpere · main · desktop/ModelLibrary.cs · Requires LA-005
Scan user-selected paths asynchronously, excluding projector and draft files from primary models. Group split GGUFs and report missing shards. Preserve original files and test cancellation, access errors and duplicate roots.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Awaiting evidence

### LA-009 — Expose supported inference controls
- [ ] Claim — pending · READY · lead-programmer
- [ ] Lead completion — pending
- Repository walladanger/llamAmpere · main · desktop/RuntimeOptions.cs · Requires LA-005
Inspect actual server help for supported cache, context, offload, preset, vision and draft options. Reject conflicts, estimate memory headroom and show the exact argument list without secrets. Test unsupported flags.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Awaiting evidence

### LA-010 — Complete the chat and log views
- [ ] Claim — pending · READY · repo-lead
- [ ] Lead completion — pending
- Repository walladanger/llamAmpere · main · desktop/ChatView.xaml, desktop/ChatView.xaml.cs · Requires LA-005
Add streaming responses, stop, copy, model identity and local transcript export. Avoid recording prompts in diagnostic logs. Verify interrupted streams, empty replies and disconnects.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Awaiting evidence

### LA-011 — Restore the CUDA build
- [ ] Claim — pending · READY · lead-programmer
- [ ] Lead completion — pending
- Repository walladanger/llamAmpere · main · scripts/windows-build.ps1 · Requires LA-005
Reproduce an x64 Release build with the supported compiler and SM86, record the exact revision and last failed target. Validate initialization separately per GPU and paired mode, without speed tests. Never pass off the CPU preview as CUDA.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Awaiting evidence

### LA-012 — Publish the repository landing page
- [x] Claim — repo-lead · Qwen4-35B-A3B Q4_K_M · Unsloth MCP stdio / coder1 · la-1222-gpu1 · 2026-12-22T12:28:36+00:00 · REVIEW · repo-lead
- [ ] Lead completion — pending
- Repository walladanger/llamAmpere · main · README.md, docs/desktop, docs/media · Requires none
Separate upstream runtime claims from local preview status. Add a branded hero, an actual rendered screenshot, reproducible launch instructions and a source-linked historical benchmark chart. Check links and redact identifiers. Do not benchmark or upload results.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Qwen4 coder1 produced the static preview page. Lead integrated real telemetry, original artwork and sourced historical numbers. Relative assets and URLs checked. No deployment.

### LA-013 — Package and verify Windows distribution
- [ ] Claim — pending · WAITING · lead-programmer
- [ ] Lead completion — pending
- Repository walladanger/llamAmpere · main · desktop/Publish.ps1, desktop/Package.wxs, desktop/Bundle.wxs · Requires LA-003, LA-006, LA-011
Package GUI, console, backend, legal notices and both icons. Generate hashes, verify ZIP contents and compare the embedded MSI. Verify install, upgrade, shortcuts and uninstall on a disposable Windows system while preserving models.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Awaiting evidence

### LA-014 — Finish desktop integration
- [ ] Claim — pending · WAITING · repo-lead
- [ ] Lead completion — pending
- Repository walladanger/llamAmpere · main · desktop/MainWindow.cs, desktop/Engine.cs · Requires LA-007, LA-008, LA-009, LA-010
Connect session selection, validated launch settings, monitor, model search and chat with no placeholder actions. Verify accessibility, mixed DPI, keyboard flow and error handling. Capture actual final application states.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Awaiting evidence

### LA-015 — Run release acceptance and handoff
- [ ] Claim — pending · WAITING · lead-programmer
- [ ] Lead completion — pending
- Repository walladanger/llamAmpere · main · docs/RELEASE-CHECKLIST.md · Requires LA-013, LA-014, LA-012
Check current candidate heads, CPU and CUDA correctness, both launch paths, model isolation, logs and known limitations. Collect reproducible evidence and update the user-facing release checklist. Leave merging and publication to the owner.
Base ec6e0ae · Inspect the current diff and prerequisites. Self-review, fix, retest and submit a scoped PR with evidence. Report blockers and security concerns to the lead.
Awaiting evidence

### OC-001 — Composer and CI repairs — PR #13
- [ ] Claim — unassigned · READY · lane lead-programmer
- [ ] Done
- Repository: walladanger/opencode; scope: packages/app, .github/workflows; dependencies: none
- Acceptance: Verify current composer layout, runner compatibility, browser and Rust failures; preserve coverage; record actual checks.
- Reference: Legacy OC-120; https://github.com/walladanger/opencode/pull/13; fork-ci-layout; verify paths
- Latest evidence: none

### OC-002 — Desktop dev profile race — PR #11
- [x] Claim — repo-lead · REVIEW · lane repo-lead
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
