# F1 · Unattended waves, parked features, and bounded re-plans

- Branch: `feat/back-to-basics-p2/F1-unattended-waves-parking` · worktree: `D:/Documents/orbits/wave-method.worktrees/back-to-basics-p2-F1`

## How to test

- A: Run the checker on plan 1 with `--outcome` to see its completed items and `next` set to `-`. With `--gate 2`, expect `nothing-to-run` and exit 1.
- B: In the unattended wave instructions, follow a run with `park` and verify that parked tasks are skipped and any stop is recorded in Git, except when another run holds the wave lock.
- C: Follow the unattended re-plan instructions for one feature. Expect appended fix waves followed by moved unfinished tasks, with the `--replan` check before committing. The checker implementation is scheduled for wave 2.

## Tasks

- A (wave 1) — Added the parked status, outcome reporting, and wave eligibility checks. Reserved the `--replan` command-line mode for wave 2.
- B (wave 1) — Documented how to run a wave unattended, skip parked work, and record outcomes for the night script.
- C (wave 1) — Documented bounded re-planning for one feature and how unfinished tasks of a parked feature move to later waves.
