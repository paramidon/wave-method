# Codex with approvals writes git again

- Plan: `plans/2026-11-28-codex-perms-one-target/plan-1/` · slug: `codex-perms-one-target-p1` · tracking branch: `plan/codex-perms-one-target-p1` · created 2026-11-28 · base: 4239ab5 · planned 2026-11-28 01:24 – 2026-11-28 01:31
- Index: `plans/2026-11-28-codex-perms-one-target/index.md` part 1
- Re-plans:
  - 2026-11-28 at 3708038, 01:38 – 01:41: I1, I2 → P2; new E in wave 2, before C · fixes: F1 (I1, I2)
  - 2026-11-28 at 9b96662, 02:46 – 03:05: I3, I4, I5 → P3; I7 → P4; I8 → P5; new F, G, H in wave 3 and I in wave 4 · fixes: F1 (I3, I4, I5, I7, I8) · escalated: F1

## Features
A feature reaches the main branch only as a whole, when all its tasks are ✅ or ➖ and the user approved it after review.

| ID | Slug | Title | P | Tasks (wave) | Done when | Status | Waiting for | Branch | Merged |
|---|---|---|---|---|---|---|---|---|---|
| F1 | `codex-escalated-writes` | Codex with approvals writes git again | P1, P2, P3, P4, P5 | A (1), B (1), E (2), C (2), D (2), F (3), G (3), H (3), I (4) | acceptance tests of `solutions/P1-codex-escalated-writes.md` hold, 1 and 2 by the rehearsal record; acceptance tests of `solutions/P3-codex-stop-verbatim.md` and `solutions/P4-task-commit-bom.md` hold, P3 test 6 and the R1b row by the re-run; the checks of `solutions/lite.md` P2 and P5 hold; checker tests OK; `git diff --check main` clean | ✅ merged | | `feat/codex-perms-one-target-p1/F1-codex-escalated-writes` | 2685d1a |

Merged: short hash of the merge commit into the main branch.

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, B | ✅ (fixed by E, wave 2) |
| 2 | `waves/w02.md` | E, C (after E), D (after C) | ✅ (fixed by F, G, H, wave 3) |
| 3 | `waves/w03.md` | F, G, H | ✅ |
| 4 | `waves/w04.md` | I | ✅ (I17, I18, I19 accepted by the user) |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `codex-escalation-rule` | F1 | 1 | medium | ✅ |
| B | `skills-escalate-writes` | F1 | 1 | medium | ✅ (fixed by E, wave 2) |
| C | `codex-escalation-rehearsal` | F1 | 2 | medium | ✅ (fixed by F, G, H, wave 3) |
| D | `codex-escalation-docs` | F1 | 2 | low | ✅ |
| E | `wave-auto-stop-wording` | F1 | 2 | low | ✅ |
| F | `codex-stop-verbatim` | F1 | 3 | high | ✅ |
| G | `task-commit-no-bom` | F1 | 3 | high | ✅ |
| H | `status-leftovers-listed` | F1 | 3 | high | ✅ |
| I | `codex-fix-rehearsal` | F1 | 4 | high | ✅ (I17, I18, I19 accepted by the user) |

Files, prompts and dependencies are in the wave files. Branch names, statuses and their rules:
`wave-plan/layout.md` of the wave skills. Marks are committed on the tracking branch `plan/codex-perms-one-target-p1`
and reach the main branch with each feature merge.

## User problems

- P1 — `wave-auto` stops `git-read-only` in Codex before trying, though Codex can get each git write approved (a
  regression of v2.13.0) → F1 · `solutions/P1-codex-escalated-writes.md`
- P2 — two wording gaps of `wave-auto` found in wave 1: the stop rule for git writes `none` is not found by its check,
  and a task's `git-read-only` can be lost → F1 · `solutions/lite.md` (low)
- P3 — in Codex the `git-read-only` stop line, its permission block and the report of a run with no step are written
  in words of their own, not as their templates (I3, I4, I5) → F1 · `solutions/P3-codex-stop-verbatim.md`
- P4 — a task commit subject and the task's new files start with a byte order mark, and the wave merged them (I7) →
  F1 · `solutions/P4-task-commit-bom.md`
- P5 — `wave-status` lists an already removed worktree as a leftover (I8) → F1 · `solutions/lite.md` (low)

## How to try

- F1 — in a git repository without the permission profile, install the F1 branch's skills into it (`install.ps1
  -Target <repository>`), open it in Codex with default permissions and automatic approval review and type
  `$wave-auto <a small list>` (the project's skill, not `$wave-method:…`) → `Capabilities: … git writes escalated`, no
  stop, and the branch `triage/<topic>` appears after Codex approves the commands. With
  `codex exec -s workspace-write -c 'approval_policy="never"' '$wave-auto <list>'` instead → the stop line
  `Stop git-read-only: <repository>\.git — next: …`, the permission block word for word with your paths
  (backslashes on Windows) and the report with `### Steps` `none`; before: it stopped at once in both cases, pointing
  only at `layout.md`, and after the fix of wave 2 it still wrote the stop and the block in words of its own.

## Known test failures before start

- none — `python skills/wave-plan/scripts/test_status_check.py` → 43 tests OK on `main` at 4239ab5; `status_check.py`
  on every `examples/*/` → no output; `git diff --check` → no output. The same on the F1 branch at 535142d (re-plan)
  and at bd3515d (re-plan of I3-I8).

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
- The permission block is printed in English as written, also to a user who writes in another language: a fixed
  text can be compared and is text for config files (P3; before, its prose was translated).
- Task I spends Codex quota again (R1b about 1.4 million input tokens, mostly cached, R2b about 0.1 million).
- The plugin installed in Codex gets the fix only with the next release (`CONTRIBUTING.md`, "Releasing"); making the
  release is not part of this plan.
