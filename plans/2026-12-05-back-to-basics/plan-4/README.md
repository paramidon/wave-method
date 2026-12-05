# Back to basics, part 4: the morning report and the night-run guide

- Plan: `plans/2026-12-05-back-to-basics/plan-4/` · slug: `back-to-basics-p4` · tracking branch: `plan/back-to-basics-p4` · created 2026-12-05 · base: 5d98dfa · planned 2026-12-05 13:46 – 2026-12-05 13:58
- Index: `plans/2026-12-05-back-to-basics/index.md` part 4
- Re-plans: none

## Features
A feature reaches the main branch only as a whole, when all its tasks are ✅ or ➖ and the user approved it after review.

| ID | Slug | Title | P | Tasks (wave) | Done when | Status | Waiting for | Branch | Merged |
|---|---|---|---|---|---|---|---|---|---|
| F1 | `morning-report-guide` | One morning report per night, led by what needs you, and a README guide to the night run | P6, P8 | A (1), C (1), B (2), D (2) | acceptance tests 1–16 of `solutions/P6-morning-report.md` and 1–6 of `solutions/P8-night-setup-guide.md` hold; checker tests and the night suite green on Windows and in Linux | 🔄 in progress | wave 2 | `feat/back-to-basics-p4/F1-morning-report-guide` | |

Merged: short hash of the merge commit into the main branch.

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, C | ✅ |
| 2 | `waves/w02.md` | B, D | 🔄 since 2026-12-05 14:36 |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `render-morning-report` | F1 | 1 | medium | ✅ |
| C | `guide-night-setup` | F1 | 1 | medium | ✅ |
| B | `wire-report-driver` | F1 | 2 | medium | 🔄 |
| D | `guide-morning-review` | F1 | 2 | low | 🔄 |

Files, prompts and dependencies are in the wave files. Branch names, statuses and their rules:
`wave-plan/layout.md` of the wave skills. Marks are committed on the tracking branch `plan/back-to-basics-p4` and reach
the main branch with each feature merge.

F1 is ready for review after wave 2. No wave waits for another feature's merge.

## User problems

- P6 — The night driver writes one report per night, as a file and in its log, led by parked features and stops, then ready features, what did not start and the waves that ran; a night never reads as done while something stopped → F1 · `solutions/P6-morning-report.md`
- P8 — The README explains the night run on a Linux host (install, config, PATH, permissions, timer, queue, the morning report, merging in the morning) → F1 · `solutions/P8-night-setup-guide.md`

## How to try

- F1 — Run `python -B night/tests/test_report.py sample` (any OS, no paid call) → it prints the report of a sample night: `# Night 2026-12-05: needs attention`, then "Needs you" with F1 of the first plan parked (problem I2, the time of its night re-plan, what is still open), then the ready features with how to test and both merge commands, what did not start and a table of the five calls; before: only a few `night:` lines in the service log. In WSL, `python3 -B -m unittest discover -s night/tests -p test_night.py -k test_two_plans -v` passes with the report checks of a whole driver night. Open README "Night runs on Linux" → install, config, PATH, permissions, timer, queue, first night and the morning steps on one page; before: only comments in `night/`.

## Known test failures before start

- None on `main` at `5d98dfa`: `skills/wave-plan/scripts/test_status_check.py` 54 tests OK (Windows), both example plans pass the checker, `python3 -B -m unittest discover -s night/tests -v` 55 tests OK with no skip in WSL Ubuntu (bubblewrap and socat installed). On Windows the night suite skips its Linux tests.

## Assumptions

- Part 3 is merged on main (F1, `fb48f52`). Its open entries I1, I2, I4–I8, I11, I12 (`plan-3/problems.md`) stay with part 3; this plan neither fixes nor depends on them. The guide tells the user to make the first night a watched one (I5) and to run the night tests on the host (I7).
- P6 and P8 form one feature: the guide describes the report and its `REPORT_DIR` setting, so it is wrong on main without P6 (and a separate guide feature would wait for a merge).
- P8 is re-judged `medium` (the index said `low`): one README section of about 120 lines over twelve topics, with facts that must match the driver, plus three other README fixes and CONTRIBUTING. It gets its own solution file and two tasks (C before the report exists, D after).
- The README of `main` has no section about unattended runs inside one session (grep for `wave-auto`, `autonomous`, `integration/` finds nothing), so P8 only adds and corrects; "Nothing is ever pushed" becomes false with the driver and is rewritten.
- `REPORT_DIR` is optional: empty writes the report only to the log; a configured folder that is missing or not writable at the end of the night does not cancel the night, it makes the exit at least 1. The report file is `<REPORT_DIR>/<night date>.md`, mode 0644, rewritten whole at the end of every run of that night from the journal and the local plan branches; no report is written before the night is known (config error, lock refused, outside the window).
- "How to test" and the merge command of a ready feature come from its brief `reviews/<feature>.md` on the local tracking branch; a feature without a brief shows `How to test: not recorded — <Done when>`.
- The report is English product text. The night's exit codes and decisions do not change; the report only adds that its title says "ready for review" only when the exit is 0 and "Needs you" is empty.
