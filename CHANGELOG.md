# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed
- `asvs_scanner.py`: a line holding a secret is no longer copied into reports; skipped folder names are matched below the scanned root only (a checkout under a folder named `build` was not scanned at all).
- `deploy_init.ps1`: UTF-8 BOM, so Windows PowerShell 5.1 reads its non-ASCII text correctly.

### Added
- `installer/`: first step (E1) of the Python installer: domain, derived inventory, path safety, atomic replace, shared lock, backups, single entry point `installer/install.py`, and an exit-code parity suite against the Bash and PowerShell scripts.
- Python installer, steps E2 to E6: `python installer/install.py install | verify | uninstall | capture | restore | scan-fuites` (Python 3.9+, standard library only, git 2.26+), with ownership proof by recorded hashes or Git history, and the differences from the scripts listed in `installer/parite.md`.

### Removed
- The PowerShell and bash scripts of `bundle/scripts/` (`install`, `uninstall`, `verify`, `capture`, `restore`, `scan-fuites`, `sync-lib`) and their test suites: replaced by `python installer/install.py`. Each assertion of the removed suites maps to a Python test in `installer/parite.md`; the exit-code and report parity tests run the scripts of commit `c7c437f`.
- Removed every reference to components outside this repository: the interop document, the import line in `CLAUDE.md` (the installer no longer adds, reads or removes it, and keeps it when present), the `--remove-import` option, the external agents and core file in `--remove-core` (which now removes only the `sdlc-*` agents), and the zone of `scan-fuites` that matched an external folder.

### Changed
- `sdlc-*-dev` agents and `/sdlc:dev`: two rules carried back from an installed copy. Files are written with Write and Edit, never through a Bash heredoc or redirection; side effects of a mutation check that disables a cleanup, isolation or safety mechanism are redirected or cleaned, and any residue is reported.
- `sdlc-system-analyst`, `/sdlc:init`, `/sdlc:plan`: internal review codes removed from the instructions.
- `sdlc-reviewer`: review loop rules. New diff only from round 3, change of approach when round 3 is not approved, the user decides at round 5; the reviewer template receives earlier findings (`{PREVIOUS_FINDINGS}`).
- Model IDs: `model_profiler.py`, the `model_overrides` enum of `sdlc-config.schema.json`, `model-profiles.md`, `SKILL.md` and both READMEs move from `claude-haiku-4-5` / `claude-sonnet-5` to `claude-haiku-5-5` / `claude-sonnet-5-5` (Opus stays `claude-opus-5-5`), matching the agents' frontmatter. A project whose `model_overrides` still names an old ID keeps that model but no longer escalates it: replace the value. A test now checks that the profiler, the schema enum and the agents' frontmatter agree.
- Agents: each `sdlc-*` agent pins a default model in its frontmatter (`claude-haiku-5-5` for simple, `claude-sonnet-5-5` for exec, `claude-opus-5-5` for design); a model resolved from `model_profile` and passed to the subagent call still takes precedence. Effort raised: exec agents `high` (test-designer keeps the default), `sdlc-discussion-facilitator` `xhigh`. `AGENTS.md` and `model-profiles.md` updated.
- `verify` (Python) returns 2 (unavailable) when HEAD holds no file of the SDLC domain, instead of the vacuous 0 of the scripts (decision of 2026-11-26).
- Uninstall removes only the bundle files whose hash matches the install manifest (`file_hashes`); a personal or hand-modified file in an SDLC folder is kept and reported. An older install whose manifest has no `file_hashes` keeps the previous behavior, with a warning before removal.

### Fixed
- Python `restore` and `uninstall` refuse (3), before any change, to remove a Windows read-only file that has other hard links, the install manifest included; `restore` used to clear the read-only attribute of the outside link.
- Python `uninstall` also scans a skill folder proven by `retained_hashes` when the last install omitted that skill, so its untouched files are removed instead of left behind.
- Python `restore` records the deployment trace for the files it wrote even when the post-check fails (code 7), and never for a file it did not write; with nothing to deploy it does not read the install registry.
- Python `install --dry-run` and `restore --dry-run` never fetch a missing object of a partial clone: Git runs with `--no-lazy-fetch` (a missing object gives 2), and a Git without that option is refused (2) in a partial clone (`extensions.partialClone`, a `promisor` remote or a `partialclonefilter` remote).
- `fsops.safe_replace` no longer leaves a `.sdlc-tmp-*` file on Windows when replacing a read-only file fails.
- Python `restore` publishes in the install registry only the skills of the files it actually wrote (plus those already registered): a failed write in a new skill no longer declares it installed.
- `bundle/docs/SYNC.md` no longer claims that a failed write aborts before any change: a deployment can be partial, and the doc says how to rerun or recover from `_backups/`.
- `capture.sh` refused nothing when RefRoot did not exist (GNU `realpath` accepts a missing last component) and seeded an empty sync base in live; both `capture` scripts now require existing directories (code 2).
- PowerShell `Acquire-SyncLock` went on WITHOUT the lock when the lock path was a directory (the Bash form); it now refuses like any held lock.
- `get_file_hash_byteexact` (Bash) hashed a `\`-prefixed line for Windows paths with backslashes, so `verify.sh` reported false HASH DIFF; it now hashes stdin.
- `capture` (Bash and PowerShell) finishes an interrupted capture: when a file was copied to the reference but the commit was rejected, the next run commits it instead of reporting "nothing to capture"; when the commit landed but the sync base was not written, the next run refreshes the base.
- `planchers.assert.ps1` no longer crashes on the removed `core` counter; pinned floors updated to the current domain (14 skills, 12 agents, 19 commands).
- AQ Gate (`check_sdlc.py`) now depends on `documentation_tier`. A standard project initialised
  with the untouched templates used to pass (exit 0); unfilled template placeholders are now
  errors at every tier except `none` and absent. The `minimal` tier checks `HANDOFF.md` and
  `RESUME.md` instead of requiring a version folder. The `standard` tier accepts E→P without
  `A###`/`T###`. Tier `none` reports SKIPPED, never PASS. `full` requires `asvs_level >= 1`,
  `exhaustive` requires `>= 2`.
- Version folders are compared by number (`v10.0.0` after `v9.0.0`), not alphabetically.
- Placeholder detection compares document lines with the shipped templates, so partly filled
  documents are caught and legitimate `<...>` values are not. `check_sdlc.py --phase plan` skips
  `4_tests.md`, which is written during development; `/sdlc:plan` and `/sdlc:dev` use it.
- The planned `--today` option (reference date for the HANDOFF age check) is available for tests.
- An invalid `sdlc-config.json` exits 2, as documented.
- The PowerShell wrapper reports `SKIPPED` and exposes `warnings` in its JSON output.
- The documentation no longer claims that the gate measures test coverage.
- `wave_planner.py` (and `worktree_helper.py select`, which relies on it) ignores code blocks: an
  example `#### P999` in a fenced block no longer becomes a task, a write-set or an annotated wave.
  Annotation rewrites only the wave number, so text around it (a code block included) is kept.
- A code block closes only on a fence of its opening character (```` ```~ ```` no longer closes
  ```` ``` ````), in both `check_sdlc.py` and `wave_planner.py`; a test keeps the two patterns equal.
  Inline code such as ```` ```x``` ```` no longer opens a block that hid the rest of the document.
  A differential test checks the fence rule against a CommonMark parser (`markdown-it-py`, when
  installed).
- `wave_planner.py --annotate` inserts a missing `wave` field after the whole heading line, so
  `#### P001:A001 — Title` keeps its parent link.
- Field values (`Depends on`, `Target files`, `Last updated`) are read on their own line: an
  empty value no longer picks up the next lines, and the HANDOFF date must open the value.
- The PowerShell wrapper returns its JSON `ERROR` response under Windows PowerShell 5.1 when
  Python writes to stderr, instead of stopping without output.
- The HANDOFF `**Last updated**` date is read outside code blocks, so an example date no longer
  satisfies or skews the age check.
- A project document that is not valid UTF-8 is reported as a `❌` line (exit 1) instead of a
  traceback; an undecodable `sdlc-config.json` exits 2. The config is read with a tolerated BOM
  (`check_sdlc.py`, `model_profiler.py`).
- `deploy_init.ps1` writes `sdlc-config.json` without a BOM under Windows PowerShell 5.1.
  `deploy_init.sh` now copies `0_context.md`, like the PowerShell version.
- `/sdlc:plan`: the planning gate runs once, after the system analyst; the architect no longer has
  to pass a check on a `3_conception.md` that does not exist yet. A P### hangs from an A### whenever
  written A### exist, and from an E### only when there is none.

### Changed
- Code Lock: writing code for a P### no longer requires status ✅. It requires a planned, unblocked P### whose
  `--phase plan` gate passes. ✅ is set only after its T### pass with the output quoted. Developer agents, templates and
  the reference documents follow this rule.

- Optional skeletons (`2_architecture`, `4_tests`) shipped by earlier releases are recognised as not authored,
  so projects created before the change keep passing. When a template changes, its previous digest is added to
  `KNOWN_SHIPPED_SKELETONS` in `check_sdlc.py` first.
- `check_sdlc.ps1` is saved as UTF-8 with BOM, so Windows PowerShell 5.1 reads its emoji literals correctly.
- The workflow (SKILL.md, README in both languages) runs `--phase plan` before development and the release gate at the end.

### Added
- BPSE engineering practices merged into the framework (provenance and license in
  `claude/skills/sdlc/SOURCES.md`):
  - `sdlc-delivery` sub-skill and `5_delivery.template.md` (tier `full`+): CI with the
    repository's real commands, secrets by name, migrations, deployment order, health signals,
    rollback, evidence. `sdlc-finish` requires it (step 0) and builds the PR body from it.
  - `sdlc-architecture` sub-skill and its messaging checklist; "Boundaries & dependencies"
    section in `2_architecture.template.md` (if applicable, tier `full`+).
  - `sdlc-contract` sub-skill and contract sheet; the Interfaces section of
    `2_architecture.template.md` now points to a machine-readable schema.
  - `README.template.md`, written by `sdlc-delivery` at tier `full`+ only when the project
    has no README.
  - Six behavior evals (proportionality, characterization, missing tool, 202 contract, broker
    failure, routing of former BPSE requests).

### Changed
- TDD: characterization tests and tests written after the code are allowed when declared;
  `4_tests.md` records each test's level rationale, RED status (`observed` /
  `characterization` / `written-after`), command run and checks not run.
- Coverage is the project's `test_coverage_min`, an indicator rather than a universal quota, in
  every agent, standard and template.
- Code review findings keep their severity and add certainty (confirmed / uncertain /
  suggestion) and origin (introduced / pre-existing); reviews end with their limits.
- `sdlc-verify`: a missing tool is "not run", a local run does not prove remote CI, and no
  approval is ever invented.
- Architecture decisions: Verification field, simplest viable option as baseline, statuses
  `Proposed — auto-approve` and `Superseded by A###`; only the user sets `Accepted`. The
  discussion phase splits open questions into blocking and reversible.
- `3_conception.template.md`: a P### that defines a public contract names it (**Fixes
  contract**) so its consumers depend on it.
- `documentation-tiers.md` states, for each deliverable, whether the gate verifies it or it is
  indicative.
- `deploy_init.ps1 -Tier` / `deploy_init.sh --tier` create only the files of the chosen tier and
  write it (and the project name) to the config; `/sdlc:init` passes the tier. Without the
  option, every file is created as before. The bash script now parses `--force` in any position.
- The AQ Gate fails when an unfinished P### hangs from a superseded A### (retire or re-parent it),
  or when a replacing A### has no P###; any other A### in force without a P### is a warning. A
  replacement supersedes the old decision only once the user accepts it.
- `5_delivery.md` records the commit it describes; `sdlc-finish` refreshes it when the code has
  moved since.
- Deferred: the per-edit P###/T### reminder hook (BPSE plan 5.2) needs a change to the user's
  `settings.json` and is not shipped.

### Fixed
- AQ Gate (`check_sdlc.py`) now depends on `documentation_tier`. A standard project initialised
  with the untouched templates used to pass (exit 0); unfilled template placeholders are now
  errors at every tier except `none` and absent. The `minimal` tier checks `HANDOFF.md` and
  `RESUME.md` instead of requiring a version folder. The `standard` tier accepts E→P without
  `A###`/`T###`. Tier `none` reports SKIPPED, never PASS. `full` requires `asvs_level >= 1`,
  `exhaustive` requires `>= 2`.
- Version folders are compared by number (`v10.0.0` after `v9.0.0`), not alphabetically.
- Placeholder detection compares document lines with the shipped templates, so partly filled
  documents are caught and legitimate `<...>` values are not. `check_sdlc.py --phase plan` skips
  `4_tests.md`, which is written during development; `/sdlc:plan` and `/sdlc:dev` use it.
- The planned `--today` option (reference date for the HANDOFF age check) is available for tests.
- An invalid `sdlc-config.json` exits 2, as documented.
- The PowerShell wrapper reports `SKIPPED` and exposes `warnings` in its JSON output.
- The documentation no longer claims that the gate measures test coverage.
- `wave_planner.py` (and `worktree_helper.py select`, which relies on it) ignores code blocks: an
  example `#### P999` in a fenced block no longer becomes a task, a write-set or an annotated wave.
  Annotation rewrites only the wave number, so text around it (a code block included) is kept.
- A code block closes only on a fence of its opening character (```` ```~ ```` no longer closes
  ```` ``` ````), in both `check_sdlc.py` and `wave_planner.py`; a test keeps the two patterns equal.
  Inline code such as ```` ```x``` ```` no longer opens a block that hid the rest of the document.
  A differential test checks the fence rule against a CommonMark parser (`markdown-it-py`, when
  installed).
- `wave_planner.py --annotate` inserts a missing `wave` field after the whole heading line, so
  `#### P001:A001 — Title` keeps its parent link.
- Field values (`Depends on`, `Target files`, `Last updated`) are read on their own line: an
  empty value no longer picks up the next lines, and the HANDOFF date must open the value.
- The PowerShell wrapper returns its JSON `ERROR` response under Windows PowerShell 5.1 when
  Python writes to stderr, instead of stopping without output.
- The HANDOFF `**Last updated**` date is read outside code blocks, so an example date no longer
  satisfies or skews the age check.
- A project document that is not valid UTF-8 is reported as a `❌` line (exit 1) instead of a
  traceback; an undecodable `sdlc-config.json` exits 2. The config is read with a tolerated BOM
  (`check_sdlc.py`, `model_profiler.py`).
- `deploy_init.ps1` writes `sdlc-config.json` without a BOM under Windows PowerShell 5.1.
  `deploy_init.sh` now copies `0_context.md`, like the PowerShell version.
- `/sdlc:plan`: the planning gate runs once, after the system analyst; the architect no longer has
  to pass a check on a `3_conception.md` that does not exist yet. A P### hangs from an A### whenever
  written A### exist, and from an E### only when there is none.

### Changed
- Code Lock: writing code for a P### no longer requires status ✅. It requires a planned, unblocked P### whose
  `--phase plan` gate passes. ✅ is set only after its T### pass with the output quoted. Developer agents, templates and
  the reference documents follow this rule.

- Optional skeletons (`2_architecture`, `4_tests`) shipped by earlier releases are recognised as not authored,
  so projects created before the change keep passing. When a template changes, its previous digest is added to
  `KNOWN_SHIPPED_SKELETONS` in `check_sdlc.py` first.
- `check_sdlc.ps1` is saved as UTF-8 with BOM, so Windows PowerShell 5.1 reads its emoji literals correctly.
- The workflow (SKILL.md, README in both languages) runs `--phase plan` before development and the release gate at the end.

### Added
- `sdlc-wave-orchestrator`: optional per-task git worktrees (`worktree_helper.py`
  and the `wave_worktrees` config key, default `auto`): a wave with a declared write
  conflict runs each P### in its own worktree and the branches are merged back after
  the wave. Idea adapted from kunchenguid/firstmate (MIT), implemented with stdlib and git only.
- `sdlc-stow` sub-skill and `/sdlc:stow`: end-of-session sweep that captures durable
  knowledge into `SDLC_PM/STOW.md` with tiered decay (pinned, aging 30 days,
  perishable 7 days) and a git-ignored archive. `/sdlc:exit` can run it first. Concept
  adapted from the `stow` skill of kunchenguid/firstmate (MIT).
- `0_context.template.md`: a **Glossary** section (term, definition, aliases / not to be
  confused with) so whoever picks up a project reads business terms with one agreed meaning.
  Documentation only; the AQ Gate does not check it.

## [1.0.0] - 2026-09-28

First public release — framework v4.0.

### Changed
- All instructions, scripts and docs rewritten in English (skills, references, commands, agents,
  templates, script messages, tests, repository docs). `README.md` is now English;
  `README.fr.md` is the French translation (replaces `README.en.md`).
- Instructions tuned for Claude Opus 5.5: calm wording with a short reason instead of ALL-CAPS
  pressure; no "think step by step" prose; no redundant self-verification instructions (the AQ
  Gate, Code Lock and test runs stay); the code reviewer reports every issue with a severity and
  filtering happens afterwards; a standing instruction for unattended runs under
  `--auto-approve`; a time signal in the prompt of each wave subagent; a communication line for
  human-in-the-loop commands (say what you're about to do, update only on important findings,
  lead with the outcome).
- Model IDs updated: `claude-haiku-4-5`, `claude-sonnet-5`, `claude-opus-5-5` (replacing
  `claude-sonnet-4-6` and `claude-opus-4-7`).
- `/sdlc:dev` targets a wave with `--wave N`; `--vague N` is kept as an alias.
- Script output labels are now English: installer ends with `Installation complete` (was
  `Installation terminee`); verify markers `[MISSING]` / `[EXTRA]` / `[FLOOR]` (were
  `[MANQUANT]` / `[SURNUMERAIRE]` / `[PLANCHER]`); sync states `modified-both`,
  `modified-live`, `added-live`, `deleted-ref`. Flags and exit codes are unchanged.
- `sdlc-lang-dispatcher` routes each P### to the matching `sdlc-*-dev` agent.

### Added
- `output_language` field in `SDLC_PM/sdlc-config.json` (asked at `/sdlc:init`): artifacts and
  user-facing messages are written in that language, while IDs, template headings and field
  markers stay in English. Config schema version `4.0` (3.0–3.2 still accepted).
- `effort:` key in agent frontmatter, set per tier: `low` (code-auditor, archive-manager),
  `medium` (developers, analysts, test designer, quality assessor), `high` (architect,
  discussion facilitator).
- AQ Gate (`check_sdlc.py`) and wave planner accept the English field markers
  (`**Depends on**`, `**Target files**`) and the legacy French ones (`**Dépend de**`,
  `**Fichiers cibles**`).
- Migration guide `bundle/MIGRATION_v3_v4.md`.

### Removed
- Personal and local references: calls to a non-public `advisor()` tool (replaced by stating the
  root-cause hypothesis and evidence before marking a task 🚫), local paths and personal names.
- The "clean core" gate of `capture` (exit code 8) and its fixed private patterns: it only scanned
  `NESTOR.md` and `agents/nestor-*.md`, which are outside this repository's sync domains since the
  split from `nestor-agents`, so it could never trigger.

### Notes
- Marking pasted content (recommended in the Opus 5.5 prompting guide) is not implemented:
  Claude Code already marks pasted content.

## [0.1.0] - 2026-09-21

### Changed
- Split from the `nestor-sdlc` mono-repo: this repository now carries only the SDLC framework
  (skills, commands, `sdlc-*` agents, installer). The Nestor ecosystem lives in `nestor-agents`.
- Installer: the `@NESTOR.md` import is no longer added automatically; sync domains are limited
  to `sdlc*`.
- Added `docs/INTEROP.md` (working alongside `nestor-agents`).

## [0.5.0] - 2026-07-05

### Added
- MIT license.
- Contribution guide describing the expected workflow for proposing a change (branch, tests,
  commit style).
- Instructions file for AI agents, combining usage guidance and an inventory of the framework's
  capabilities.
- GitHub templates for issues and pull requests, and a community code of conduct.
- Leak-scan script: scans the repository tree and history for sensitive items before any public
  release.

### Changed
- Landing documentation (French and English) rewritten for an external audience: installation,
  use cases, project positioning.

## [0.4.0] - 2026-07-04

### Changed
- The framework's internal brand renamed throughout (skills, commands, agents, scripts) to a
  single consistent product name, with no change in behavior or features.

## [0.3.0] - 2026-07-04

### Changed
- Clear separation between the framework core, meant to be shared publicly, and the
  configuration/governance items specific to each user's installation — a prerequisite for
  public distribution without exposing private data.

## [0.2.0] - 2026-07-03

### Added
- Development cycle structured in phases (scoping, architecture, design, implementation, tests)
  with end-to-end traceability from requirements to tests.
- Blocking quality gate before any version promotion, so no regression goes unnoticed.
- Orchestration of execution in parallel waves, to run independent development tasks in parallel
  and shorten cycle times.
- Installer and uninstaller with full PowerShell/bash parity, covered by a regression test suite.

## [0.1.0] - 2026-07-01

### Added
- Initial bundle: skills, commands and assistant agents to drive a structured software
  development lifecycle, with PowerShell and bash installers.
