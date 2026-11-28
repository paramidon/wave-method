# A task-mode session gets the commit rules even when its reads are cut

- Plan: `plans/2026-11-28-task-mode-commit-rules/` · slug: `task-mode-commit-rules` · tracking branch: `plan/task-mode-commit-rules` · created 2026-11-28 · base: 5324b33 · planned 2026-11-28 04:06 – 2026-11-28 04:11
- Re-plans: none

## Features
A feature reaches the main branch only as a whole, when all its tasks are ✅ or ➖ and the user approved it after review.

| ID | Slug | Title | P | Tasks (wave) | Done when | Status | Waiting for | Branch | Merged |
|---|---|---|---|---|---|---|---|---|---|
| F1 | `task-mode-commit-rules` | A task-mode session gets the commit rules even when its reads are cut | P1 | A (1), B (1) | acceptance tests of `solutions/P1-task-mode-commit-rules.md` hold; checker tests OK; `git diff --check main` clean | ✅ merged | | `feat/task-mode-commit-rules/F1-task-mode-commit-rules` | `95e36a6` |

Merged: short hash of the merge commit into the main branch.

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, B | ✅ (I1 accepted by the user) |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `commit-rules-section` | F1 | 1 | medium | ✅ (I1 accepted) |
| B | `task-mode-pointer` | F1 | 1 | low | ✅ |

Files, prompts and dependencies are in the wave files. Branch names, statuses and their rules:
`wave-plan/layout.md` of the wave skills. Marks are committed on the tracking branch `plan/task-mode-commit-rules` and
reach the main branch with each feature merge.

Order between plans: wave 1 starts only after the commit-subject feature of `plans/2026-11-28-task-subject-slug/` is
merged into `main` (`waves/w01.md`, "Depends on").

## User problems

- P1 — a task-mode session can miss the task commit rules: `task-mode.md` points to the launch header in the middle of
  `wave-run/SKILL.md`, and a Codex task session's read of that file was cut at the output limit → F1 ·
  `solutions/P1-task-mode-commit-rules.md`

## How to try

- F1 — `git grep -n "Commit rules" skills/wave-run` on the feature branch, then open the section in `task-mode.md` →
  every commit rule of a task session is in that short file, and the top of `SKILL.md` sends the session there; before:
  "as the header of `SKILL.md` step 4 says", a header the cut session never read

## Known test failures before start

- none — `python skills/wave-plan/scripts/test_status_check.py` → 43 tests OK on `main` at 5324b33;
  `status_check.py` on every `examples/*/` → no output; `git diff --check` → no output

## Assumptions

- The canonical skill text is under `skills/`; `.claude/skills/` and `.agents/skills/` are installed copies and are not
  edited (`CONTRIBUTING.md`, item 3).
- The launch header keeps its own copy of the rules: a subagent gets it verbatim, so no read can cut it. The two copies
  change together (a sentence in step 4 says so).
- The `wave-auto` step prompt is not changed (solution, "Not chosen").
- Only the commit rules are covered. Other parts of long skill files are still cut in Codex: `layout.md` lost lines
  212–692 and 212–804 in the two observed task sessions.
- No Codex rehearsal: it spends quota, and one run cannot prove the absence of a cut. The next rehearsal of a Codex wave
  will show whether a task session reads `task-mode.md` alone.
