# Agent-Production-Tracker

**Quality over speed. One shared production queue for every repository.**

Central repository: [walladanger/Agent-Production-Tracker](https://github.com/walladanger/Agent-Production-Tracker). Source and operating documentation live on `main`; live state lives on `production-state`. Do not merge the state branch into `main` or into a target application.

![Command structure](visuals/command-structure.svg)

Create a tailored step with `plan-step <id> chatgpt <owner/repo> <title> code <comma-deps> <comma-paths> <acceptance> --target main`. See [the mandatory worker loop](AGENTS.md#repository-specific-production-contract). New plans use an audited lead sign-off. This records acceptance separately from merging.

## Live production control

| View | Purpose |
|---|---|
| [Production checklist](https://github.com/walladanger/Agent-Production-Tracker/blob/production-state/PRODUCTION-CHECKLIST.md) | Coding assignments, claims, dependencies and completion |
| [Maintenance checklist](https://github.com/walladanger/Agent-Production-Tracker/blob/production-state/MAINTENANCE-CHECKLIST.md) | Red bot's narrowly scoped assignments |
| [Machine registry](https://github.com/walladanger/Agent-Production-Tracker/blob/production-state/TASK_REGISTRY.json) | Authoritative task and candidate state |
| [Review queue](https://github.com/walladanger/Agent-Production-Tracker/blob/production-state/REVIEW-QUEUE.md) | Candidate PRs, independent audit, quality scores |
| [History](https://github.com/walladanger/Agent-Production-Tracker/blob/production-state/PRODUCTION-HISTORY.jsonl) | Timestamped production actions |
| [Dashboard source](https://github.com/walladanger/Agent-Production-Tracker/blob/production-state/dashboard.html) | Download and open locally, or run the live read-only dashboard |

### Start using the tracker

Requires Python 3.10+, Git and GitHub write access to the state branch. Optional authenticated GitHub CLI (`gh`) supplies actual PR/check information. No third-party Python dependencies, cloud service, model download, auto-release workflow or new standalone agent runner. Commands work in PowerShell or a terminal.

```powershell
git clone https://github.com/walladanger/Agent-Production-Tracker.git
cd Agent-Production-Tracker
python -m unittest discover -s tests -v
python tracker.py list
python tracker.py claim-next repo-lead lead-session-01
python tracker.py show OC-002
```

Use a unique session ID for each OpenBot session. A claim only succeeds when the remote registry accepts and confirms it. A failed/stale push means refresh and retry, never force-push. The CLI regenerates the checklists from JSON in the same commit. Never edit generated checkboxes by hand.

For the human dashboard:

```powershell
python tracker.py serve 8765
```

Open http://127.0.0.1:8765. The dashboard refreshes from the remote state every 30 seconds while open; it shows both coding lanes, maintenance, candidate scores, history and agent statistics. The server is loopback-only and read-only; stop with Ctrl+C. Alternatively `python tracker.py export dashboard` writes an offline snapshot to `dashboard/`.

![Reservation and review flow](visuals/production-flow.svg)

## Agents and quality

Repo Lead handles even IDs, Lead Programmer odd IDs; GitHub Ops handles M-series IDs. Stable project prefixes let one queue serve multiple repositories. Warwick retains reassignment, reopen, merge and integration authority. Lead sign-off applies to new plan steps. ChatGPT provides independent audit. A reservation is not a decision about code quality. If competing implementations already exist, preserve both in separate PRs and audit every current candidate. Failed required tests, material security defects and broken functionality disqualify a candidate. Speed earns zero points.

| Criterion | Weight |
|---|---:|
| Correctness | 25% |
| Architecture | 20% |
| Security and stability | 20% |
| Tests and reliability | 15% |
| Performance | 15% |
| Documentation | 5% |

## Reference

- [AGENTS.md](AGENTS.md): binding operating rules for agents.
- [CLI and integration guide](docs/OPERATING-GUIDE.md): command examples, review and handoff.
- [OpenBot group prompt](docs/OPENBOT-GROUP-PROMPT.md): paste once into the existing group.
- [OpenCode migration](docs/OPENCODE-MIGRATION.md): mapped initial tasks and their dependencies.
- [Architecture and trust boundaries](docs/ARCHITECTURE.md): coordination, concurrency and limitations.
- [Verification](docs/VERIFICATION.md): tested behavior and remaining acceptance work.

This project is a coordination controller and an integration contract, not an automatic code generator or merge bot. The OpenBot native UI adapter is not installed; local bots can use the CLI through their existing shell tools. Role checks in the CLI are cooperative, not cryptographic identity authentication. Do not give agents permission to bypass repository rules or share credentials that allow unauthorized merges. This repository is public; use sanitized evidence only, or move sensitive project state to a private repository via `--remote`.
