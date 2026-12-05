# Back to basics, part 3 — Linux night driver

- Plan: `plans/2026-12-05-back-to-basics/plan-3/` · slug: `back-to-basics-p3` · tracking branch: `plan/back-to-basics-p3` · created 2026-12-05 · base: c840bb5 · planned 2026-12-05 03:42 – 2026-12-05 03:48
- Index: `plans/2026-12-05-back-to-basics/index.md` part 3
- Re-plans: none

## Features

A feature reaches main after all its tasks are ✅ or ➖, its checks pass and the user approves it.

| ID | Slug | Title | P | Tasks (wave) | Done when | Status | Waiting for | Branch | Merged |
|---|---|---|---|---|---|---|---|---|---|
| F1 | `linux-night-driver` | Run a queue overnight and publish branches for review | P5 | A (1), B (1), C (1), D (1), E (2), F (2), G (2) | Tests 1–6 of `solutions/P5-night-driver.md` pass on Linux, including isolation, reboot and two plans on a bare origin | ✅ merged | | `feat/back-to-basics-p3/F1-linux-night-driver` | fb48f52 |

Merged records the short merge hash on main.

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, B, C, D | ✅ |
| 2 | `waves/w02.md` | E, F, G (after E, F) | ⚠️ I1, I2, I4, I5, I6, I7, I8, I11, I12 |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `confine-claude-sessions` | F1 | 1 | medium | ✅ |
| B | `sync-review-branches` | F1 | 1 | medium | ✅ |
| C | `persist-night-decisions` | F1 | 1 | medium | ✅ |
| D | `script-fake-sessions` | F1 | 1 | medium | ✅ |
| E | `drive-night-queue` | F1 | 2 | medium | ✅ |
| F | `install-night-timer` | F1 | 2 | low | ✅ |
| G | `verify-night-outcomes` | F1 | 2 | medium | ✅ |

Files, dependencies and prompts are in the wave files. Status changes are committed on `plan/back-to-basics-p3`.
F1 is ready for review after wave 2. No wave waits for another feature merge.

## User problems

- P5 — Run a configured Linux queue in fresh, restricted Claude sessions with time and spending limits, one re-plan per feature, parking, restart, locking and Git publication for morning review → F1 · `solutions/P5-night-driver.md`

## How to try

- F1 — On Linux run `python -B -m unittest discover -s night/tests -p test_night.py -k test_two_plans -v`. Previously each wave needed a separate manual launch. The passing scenario now proves one re-plan, a final park, two other features ready for review and review branches on a local bare origin with main unchanged. It uses a fake Claude and no paid calls.

## Known test failures before start

- None on main at `c840bb5`. All 54 tests in `skills/wave-plan/scripts/test_status_check.py` passed. Both example folders passed the checker and returned `next 1`. The merged part 2 returned `next -`. The new Linux suite is planned work.

## Assumptions

- Part 2 is merged on main (F1, `ab7e165`). Use its unattended commands and checker unchanged. The night launcher, safeguards, deployment examples and tests ship together. P6 and P8 own the morning report and setup guide in part 4.
- One dedicated clean target clone per config, one origin and one stable queue per local night. A local-only or ahead plan or feature can contain unpublished work after a reboot. Keep it. Divergence stops that plan. Main must match origin after fast-forward.
- The operator provisions a non-root Linux account with bubblewrap, nested user namespaces, socat, preinstalled checks and CLI credentials. The plugin clone is read-only for the session. Only the target and sibling worktrees allow persistent writes. A uses doubles where necessary. G needs real Linux isolation and may require task mode.
- The driver records a re-plan attempt before launch and reserves the remaining configured budget when cost is lost. An interrupted active wave needs a human. A parked decision survives even when no later wave records it in Git.
- The dependency and CI guard uses the documented default patterns plus project-specific globs. Flagged feature branches are published for inspection with the park reason retained locally. The driver never approves or merges features.
- Use the installed planning and execution skills for this plan. The future night process uses the skills and checker from the same wave-method clone.
