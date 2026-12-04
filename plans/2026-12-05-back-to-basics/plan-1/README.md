# Back to basics, part 1: four skills again, and slice-first cutting

- Plan: `plans/2026-12-05-back-to-basics/plan-1/` · slug: `back-to-basics-p1` · tracking branch: `plan/back-to-basics-p1` · created 2026-12-05 · base: d9b756d · planned 2026-12-05 01:18 – 2026-12-05 01:34
- Index: `plans/2026-12-05-back-to-basics/index.md` part 1
- Re-plans: none

## Features
A feature reaches the main branch only as a whole, when all its tasks are ✅ or ➖ and the user approved it after review.

| ID | Slug | Title | P | Tasks (wave) | Done when | Status | Waiting for | Branch | Merged |
|---|---|---|---|---|---|---|---|---|---|
| F1 | `back-to-four-skills` | Skills back at v2.12.0 with eleven kept fixes; triage and planning cut vertical slices | P1, P7 | A (1), B (1), C (1), D (1), E (2), F (2) | acceptance tests 1–8 of `solutions/P1-rollback-to-v2-12.md` (test 5 then lists 17 paths, with `skills/wave-plan/SKILL.md`) and 1–4 of `solutions/P7-slice-first-cutting.md` hold; check command green | ✅ merged | | `feat/back-to-basics-p1/F1-back-to-four-skills` | 052c933 |

Merged: short hash of the merge commit into the main branch.

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, B, C, D (after A, B, C) | ✅ (I1 accepted by the user) |
| 2 | `waves/w02.md` | E, F | ✅ (I2, I3 accepted by the user) |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `wave-run-kept-fixes` | F1 | 1 | medium | ✅ (I1 accepted by the user) |
| B | `plan-layout-status-check` | F1 | 1 | low | ✅ |
| C | `other-skills-docs-restore` | F1 | 1 | low | ✅ |
| D | `changelog-whole-check` | F1 | 1 | low | ✅ |
| E | `triage-slices-night-schedule` | F1 | 2 | low | ✅ (I2 accepted by the user) |
| F | `plan-one-feature-rule` | F1 | 2 | low | ✅ (I3 accepted by the user) |

Files, prompts and dependencies are in the wave files. Branch names, statuses and their rules:
`wave-plan/layout.md` of the wave skills. Marks are committed on the tracking branch `plan/back-to-basics-p1` and
reach the main branch with each feature merge.

## User problems

- P1 — Roll the skills, examples, README, CONTRIBUTING, installers and plugin manifests back to v2.12.0 and re-apply eleven later fixes → F1 · `solutions/P1-rollback-to-v2-12.md`
- P7 — Triage and planning cut vertical slices so night runs do not wait on each other; triage prints a night schedule → F1 · `solutions/P7-slice-first-cutting.md`

## How to try

- F1 — run `git ls-files skills | cut -d/ -f2 | sort -u` → four skills, no `wave-auto`; run the `git grep` of
  acceptance test 2 in `solutions/P1-rollback-to-v2-12.md` → no output; run
  `python skills/wave-plan/scripts/test_status_check.py` → 21 tests OK, among them `test_merged_hash_on_unmerged`;
  open `skills/wave-run/task-mode.md` → a section "Commit rules"; open `skills/wave-triage/SKILL.md` → step 5 starts
  with three cutting rules and step 8 asks for a night schedule; before: five skills, autonomous flow and
  integration branches all over the skills, no night schedule

## Known test failures before start

- none — `main` at `d9b756d`: `test_status_check.py` 46 tests OK, `test_layout.py` 7 tests OK, `status_check.py` exit 0
  on the three examples. After wave 1 the suite is `test_status_check.py` alone, with 21 tests, and two examples.

## Assumptions

- P1 and P7 are one feature. P7 changes files that P1 restores, so a separate P7 feature would need an `F1 merged`
  dependency and wait for the user's review in the middle of the plan; P7's own rule ("avoid `F<k> merged`
  dependencies inside a plan when one feature can hold the work") makes them one. The review brief lists the
  rollback tasks (wave 1) apart from the slicing tasks (wave 2).
- The changelog keeps every entry and gets one `- Unreleased — …` entry that says what was removed and why and that
  the next release is v3.0.0 (from the index).
- `.github/workflows/release.yml` drops its `test_layout.py` line, which makes it equal to its v2.12.0 text (from the
  index).
- `.claude-plugin/plugin.json` keeps `"version": "2.15.0"`: CONTRIBUTING forbids editing it by hand and the release
  workflow writes 3.0.0 when the tag is pushed; only its description goes back to v2.12.0.
- `examples/01-greenfield-todo-cli/` and `examples/02-bugfix-batch/` are not touched: example 01 on `main` is v2.12.0
  plus exactly the two kept commits `00b0d31` and `64fdda7` ("the fixes to example 01"), example 02 never changed.
- The kept fixes are re-expressed in v2.12.0's single `layout.md` as the exact texts of the solution; their parts
  about autonomous flow, coordinated runs, auto-approval and Codex permissions are dropped (the auto-approval
  sentence of the commit subject check, the task-mode report paragraph in a commit body, the `git-read-only` rule,
  the task-mode "Fix requests").
- Q1: `docs/rehearsals/` is deleted whole. Q2: no Codex model lookup and no exact GPT model IDs; one bullet in
  `layout.md`, "Tier gate", and one README limitation say that a Codex session cannot name its model and runs only
  `low` tasks; the v2.12.0 tier table stays as it is.
- CONTRIBUTING goes back to v2.12.0 as a whole; its check list again runs `status_check.py` on example 01 only.
- P7 adds no number: `skills/wave-triage/difficulty.md` stays as it is. Features whose code depends on each other
  become one feature; an `F<k> merged` dependency remains only when the user asks to review one feature first.
- The waves of this plan run with the wave skills installed in the session (plugin v2.15.0), not with the files
  they change; the rollback reaches the installed skills only with the next release.
