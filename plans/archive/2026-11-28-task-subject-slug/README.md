# Task commit subjects name the plan; Limitations agree

- Plan: `plans/2026-11-28-task-subject-slug/` · slug: `task-subject-slug` · tracking branch: `plan/task-subject-slug` · created 2026-11-28 · base: cadeb6b · planned 2026-11-28 04:00 – 2026-11-28 04:04
- Re-plans: none

## Features
A feature reaches the main branch only as a whole, when all its tasks are ✅ or ➖ and the user approved it after review.

| ID | Slug | Title | P | Tasks (wave) | Done when | Status | Waiting for | Branch | Merged |
|---|---|---|---|---|---|---|---|---|---|
| F1 | `task-commit-prefix` | A task commit subject that does not name the plan is not merged | P1 | A (1) | acceptance tests of `solutions/P1-task-commit-subject.md` hold; checker tests OK; `git diff --check main` clean | ✅ merged | | `feat/task-subject-slug/F1-task-commit-prefix` | 7a9c54c |
| F2 | `limitations-wave-end` | README Limitations agree about the end of a wave in Codex | P2 | B (1) | the check of `solutions/lite.md` P2 holds; `git diff --check main` clean | ✅ merged | | `feat/task-subject-slug/F2-limitations-wave-end` | 0cef67f |

Merged: short hash of the merge commit into the main branch.

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, B | ✅ (I1–I4 accepted by the user) |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `check-commit-subject` | F1 | 1 | medium | ✅ (I1, I2 accepted) |
| B | `limitations-wave-end` | F2 | 1 | low | ✅ (I3, I4 accepted) |

Files, prompts and dependencies are in the wave files. Branch names, statuses and their rules:
`wave-plan/layout.md` of the wave skills. Marks are committed on the tracking branch `plan/task-subject-slug` and reach
the main branch with each feature merge.

## User problems

- P1 — a task commit subject can name the project instead of the plan slug (`textkit F1 / A: …` for
  `textkit-slug F1 / A: …`) and the wave step accepts it, so auto-approval never checks that commit's model → F1 ·
  `solutions/P1-task-commit-subject.md`
- P2 — README "Limitations", the `wave-auto` bullet: one sentence says the end of a wave in Codex is not verified, the
  next says Codex ran a wave up to the merge → F2 · `solutions/lite.md` (low)

Both were accepted in `plans/2026-11-28-codex-perms-one-target/plan-1` (I17 and I19, `waves/w04.md`, "Closed
problems") so that its feature could go to review.

## How to try

- F1 — `git grep -n -e "Commit subject" -e "not the project's name" skills/wave-run` on the feature branch → the check
  in step 5, the launch header and the task-mode rule; before: only the bare format
  `<plan> <feature-id> / <task-id>: <short>`, and a commit named after the project was merged
- F2 — read README "Limitations", the `wave-auto` bullet → it says which Codex run did not reach the end of a wave and
  which one did; before: "the end of a wave in Codex … is not verified yet" next to a Codex wave run to the merge

## Known test failures before start

- none — `python skills/wave-plan/scripts/test_status_check.py` → 43 tests OK on `main` at cadeb6b;
  `status_check.py` on every `examples/*/` → no output; `git diff --check` → no output

## Assumptions

- The canonical skill text is under `skills/`; `.claude/skills/` and `.agents/skills/` are installed copies and are not
  edited (`CONTRIBUTING.md`, item 3).
- The launch header alone would not have stopped the observed failure: the task ran in task mode, without that header.
  So task mode says what `<plan>` is too, and step 5 checks both paths (solution, "Cause").
- Auto-approval condition 4 (`wave-plan/layout.md`) stays as it is: step 5 keeps a wrongly named task commit out of the
  feature branch. Commits already merged by an earlier wave are not renamed.
- No Codex rehearsal: it spends quota, and the new check is a text rule over a `git log` listing, tried on a scratch
  repository by task A. The next rehearsal of a Codex wave will show whether a task session obeys it.
- Not part of this plan: in the observed run the task session's reads of long skill files were cut by Codex's output
  limit, so other rules of the launch header (adding files by name, no byte order mark) did not reach it either
  (solution, "Cause").
- The README correction gets no `CHANGELOG.md` line: it changes no skill behaviour.
