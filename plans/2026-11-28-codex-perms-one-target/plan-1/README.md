# Codex with approvals writes git again

- Plan: `plans/2026-11-28-codex-perms-one-target/plan-1/` · slug: `codex-perms-one-target-p1` · tracking branch: `plan/codex-perms-one-target-p1` · created 2026-11-28 · base: 4239ab5 · planned 2026-11-28 01:24 – 2026-11-28 01:31
- Index: `plans/2026-11-28-codex-perms-one-target/index.md` part 1
- Re-plans:
  - 2026-11-28 at 3708038, 01:38 – 01:41: I1, I2 → P2; new E in wave 2, before C · fixes: F1 (I1, I2)

## Features
A feature reaches the main branch only as a whole, when all its tasks are ✅ or ➖ and the user approved it after review.

| ID | Slug | Title | P | Tasks (wave) | Done when | Status | Waiting for | Branch | Merged |
|---|---|---|---|---|---|---|---|---|---|
| F1 | `codex-escalated-writes` | Codex with approvals writes git again | P1, P2 | A (1), B (1), E (2), C (2), D (2) | acceptance tests of `solutions/P1-codex-escalated-writes.md` hold, 1 and 2 by the rehearsal record; the check of `solutions/lite.md` P2 holds; checker tests OK; `git diff --check main` clean | ⚠️ blocked I3, I4, I5, I6, I7, I8, I9, I10, I11, I12, I13, I14, I15, I16 | I3, I4, I5, I6, I7, I8, I9, I10, I11, I12, I13, I14, I15, I16 | `feat/codex-perms-one-target-p1/F1-codex-escalated-writes` | |

Merged: short hash of the merge commit into the main branch.

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, B | ✅ (fixed by E, wave 2) |
| 2 | `waves/w02.md` | E, C (after E), D (after C) | ⚠️ I3, I4, I5, I6, I7, I8, I9, I10, I11, I12, I13, I14, I15, I16 |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `codex-escalation-rule` | F1 | 1 | medium | ✅ |
| B | `skills-escalate-writes` | F1 | 1 | medium | ✅ (fixed by E, wave 2) |
| C | `codex-escalation-rehearsal` | F1 | 2 | medium | ⚠️ I3, I4, I5, I6, I7, I8, I9, I10, I11, I12, I13, I14, I15, I16 |
| D | `codex-escalation-docs` | F1 | 2 | low | ✅ |
| E | `wave-auto-stop-wording` | F1 | 2 | low | ✅ |

Files, prompts and dependencies are in the wave files. Branch names, statuses and their rules:
`wave-plan/layout.md` of the wave skills. Marks are committed on the tracking branch `plan/codex-perms-one-target-p1`
and reach the main branch with each feature merge.

## User problems

- P1 — `wave-auto` stops `git-read-only` in Codex before trying, though Codex can get each git write approved (a
  regression of v2.13.0) → F1 · `solutions/P1-codex-escalated-writes.md`
- P2 — two wording gaps of `wave-auto` found in wave 1: the stop rule for git writes `none` is not found by its check,
  and a task's `git-read-only` can be lost → F1 · `solutions/lite.md` (low)

## How to try

- F1 — in a git repository without the permission profile, install the F1 branch's skills into it (`install.ps1
  -Target <repository>`), open it in Codex with default permissions and automatic approval review and type
  `$wave-auto <a small list>` (the project's skill, not `$wave-method:…`) → `Capabilities: … git writes escalated`, no
  stop, and the branch `triage/<topic>` appears after Codex approves the commands. With
  `codex exec -s workspace-write -c 'approval_policy="never"' '$wave-auto <list>'` instead → `Stop git-read-only` with
  two ready blocks holding your paths; before: it stopped at once in both cases, pointing only at `layout.md`.

## Known test failures before start

- none — `python skills/wave-plan/scripts/test_status_check.py` → 43 tests OK on `main` at 4239ab5; `status_check.py`
  on every `examples/*/` → no output; `git diff --check` → no output. The same on the F1 branch at 535142d (re-plan).

## Assumptions

- The canonical skill text is under `skills/`; `.claude/skills/` and `.agents/skills/` are installed copies and are not
  edited (`CONTRIBUTING.md`, item 3).
- A subagent's escalated git write works: measured in this machine's Codex desktop logs (solution, "Evidence"), so no
  separate probe task. The rehearsal checks the new skill text end to end.
- The rehearsal runs in the Codex CLI with automatic review, which stands in for the desktop app; the app itself is not
  rehearsed. The rehearsal spends Codex quota and does not take the mouse or keyboard.
- Where the user, not the automatic reviewer, approves commands, each write asks the user; an unattended run then needs
  automatic review or the profile. Not rehearsed.
- In Codex the `Git writes:` line goes into every writing subagent's prompt, also under the profile, where it does
  nothing.
- No new stop code and no change of Claude Code behaviour.
- The profile TOML with double-quoted paths is invalid for Windows paths; fixing it in the README and the layout is
  part of F1, since the stop now prints that text filled in.
- The plugin installed in Codex gets the fix only with the next release (`CONTRIBUTING.md`, "Releasing"); making the
  release is not part of this plan.
