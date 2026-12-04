# Back to basics, part 2: unattended waves, parked features and a bounded night re-plan

- Plan: `plans/2026-12-05-back-to-basics/plan-2/` · slug: `back-to-basics-p2` · tracking branch: `plan/back-to-basics-p2` · created 2026-12-05 · base: bdf9ab1 · planned 2026-12-05 02:43 – 2026-12-05 03:08
- Index: `plans/2026-12-05-back-to-basics/index.md` part 2
- Re-plans: none

## Features
A feature reaches the main branch only as a whole, when all its tasks are ✅ or ➖ and the user approved it after review.

| ID | Slug | Title | P | Tasks (wave) | Done when | Status | Waiting for | Branch | Merged |
|---|---|---|---|---|---|---|---|---|---|
| F1 | `unattended-waves-parking` | Unattended wave runs and one-feature re-plans for a night script, parked features, all checked by `status_check.py` | P2, P3, P4 | A (1), B (1), C (1), D (2), E (2) | acceptance tests 1–6 of `solutions/P2-unattended-wave-run.md`, 1–6 of `solutions/P3-parked-features.md` and 1–5 of `solutions/P4-unattended-replan.md` hold; check command green (54 tests OK) | 🔄 in progress | wave 1 | `feat/back-to-basics-p2/F1-unattended-waves-parking` | |

Merged: short hash of the merge commit into the main branch.

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, B, C | 🔄 since 2026-12-05 03:10 |
| 2 | `waves/w02.md` | D, E | ⬜ |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `parked-outcome-gate` | F1 | 1 | medium | 🔄 |
| B | `wave-run-unattended-form` | F1 | 1 | low | 🔄 |
| C | `plan-unattended-replan` | F1 | 1 | low | 🔄 |
| D | `replan-limit-check` | F1 | 2 | medium | ⬜ |
| E | `layout-parked-status` | F1 | 2 | low | ⬜ |

Files, prompts and dependencies are in the wave files. Branch names, statuses and their rules:
`wave-plan/layout.md` of the wave skills. Marks are committed on the tracking branch `plan/back-to-basics-p2` and
reach the main branch with each feature merge.

## User problems

- P2 — `wave-run` gets an unattended form for the night script that never asks: each question gets a fixed answer or becomes a stop; it never merges or pushes; the script reads the outcome from git through `status_check.py` → F1 · `solutions/P2-unattended-wave-run.md`
- P3 — A feature status `⏸ parked`: its tasks skipped and marked ⏸, its problems raise no stop, `earlier-wave-open` looks past parked tasks in `status_check.py`, a re-plan by day moves its tasks to the end and clears ⏸, `wave-status` shows it → F1 · `solutions/P3-parked-features.md`
- P4 — `wave-plan` gets an unattended re-plan of one feature that never asks, changes no other feature, adds nothing to install and at most 3 tasks; code checks the limits → F1 · `solutions/P4-unattended-replan.md`

## How to try

- F1 — run `python skills/wave-plan/scripts/status_check.py plans/2026-12-05-back-to-basics/plan-1 --outcome` →
  tab-separated lines `plan`, `wave`, `feature`, `task` and a last line `next` `-` (nothing left to run); run the
  same with `--gate 2` → one line `stop` `nothing-to-run` `wave 2 is done`, exit 1; open `skills/wave-run/SKILL.md`
  → a section "Unattended form" whose table gives each question its unattended answer; open `skills/wave-plan/SKILL.md` → a section "Unattended re-plan";
  open `skills/wave-plan/layout.md` → sections "Parked features" and "Unattended runs"; before: `status_check.py`
  only checked statuses, every wave asked the user, and nothing could park a feature

## Known test failures before start

- none — `main` at `bdf9ab1`: `test_status_check.py` 21 tests OK; `status_check.py` exit 0 on both examples and on
  `plans/2026-12-05-back-to-basics/plan-1`. After wave 1: 38 tests; after wave 2: 54 tests.

## Assumptions

- P2, P3 and P4 are one feature: the unattended form takes `park` (P3), the gate holds P3's rule, and all three change
  `status_check.py` and the re-plan text, so separate features would need an `F<k> merged` wait or conflicting merges
  (P7's rule: dependent work stays in one feature). The review brief separates wave 1 (run and park) from wave 2
  (re-plan check and docs).
- The unattended form answers more points than the three the user named: a red check before the wave, an
  out-of-scope edit, a conflict that would change a solution and a task still red after its fix loop stop only their
  feature (an entry, the task ⚠️, its dependants skipped), not the plan, so that one failing feature does not end the
  night for the others ("Decisions already made"). Every other stop stays a stop.
- Every stop of the unattended form is written to git, also one before the wave started, except `wave-running` (the
  lock belongs to another run).
- Parking is recorded by the next unattended wave of the plan (`park` of the user's text). When no wave of that plan
  runs after the decision, the feature stays ⚠️ blocked in git; the night script's report names it parked.
- A parked feature always names an entry; parking a feature without one adds a generic entry that points to the
  caller's report.
- The night re-plan moves the feature's unfinished tasks behind its fix tasks, so they never start from its red
  branch and old wave files stay untouched; moved tasks do not count toward the limit (the check counts new minus
  moved). The re-plan by day of a parked feature uses the same move.
- A wave whose unfinished tasks are all ⏸ stays ⬜, does not block later waves and is skipped by `next`; an earlier
  wave that is ❌ or ⬜ with no unfinished task at all still blocks, as in v2.12.0.
- The gate reads only the plan folder: a feature the user merged with their own `git merge` counts as merged only after
  a `wave-run` recorded it.
- `--outcome` status words are one set for every item (`todo`, `active`, `review`, `done`, `problem`, `failed`,
  `dropped`, `parked`); the task limit reaches the check as `--max-tasks` and the skill as `max <N>`, 3 by default
  (from the index).
- `README.md` and `CONTRIBUTING.md` are not changed: part 4 (P8) documents the night run, these forms included; the
  new tests live in `test_status_check.py`, which CI and CONTRIBUTING already run.
- The waves of this plan run with the wave skills installed in the session (plugin v2.15.0), not with the files they
  change.
