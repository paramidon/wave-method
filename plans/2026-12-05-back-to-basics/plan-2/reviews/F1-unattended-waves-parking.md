# F1 · Unattended waves, parked features, and bounded re-plans

- Branch: `feat/back-to-basics-p2/F1-unattended-waves-parking` · worktree: `D:/Documents/orbits/wave-method.worktrees/back-to-basics-p2-F1`
- 👀 review since 2026-12-05 03:32

## Essence

Wave runs can use fixed answers and record outcomes in Git for a night script. A parked feature leaves other work eligible to run, and a one-feature re-plan is checked for scope and task limits before it is committed.

## How to test

1. Run the checker on `plans/2026-12-05-back-to-basics/plan-1` with `--outcome` → tab-separated plan, wave, feature, and task status lines, ending with `next` set to `-`. Run it with `--gate 2` → `nothing-to-run`, exit 1.
2. Open `skills/wave-run/SKILL.md` at “Unattended form” and `skills/wave-plan/layout.md` at “Parked features” → each decision has a fixed answer, parked tasks are skipped, and stops are recorded unless another run holds the lock.
3. In a private plan draft, run `python skills/wave-plan/scripts/status_check.py <plan folder> --replan F2 --base HEAD` for a feature F2 in the base. A draft within limits exits 0 silently. Editing another feature's row prints `replan-other-feature` and exits 1.
4. Open `skills/wave-status/SKILL.md` → the report lists parked features and uses the checker's `next` line to find an eligible wave.

## Worth a look

The three-task default counts net new tasks. Replacements for unfinished tasks moved into later waves do not count toward that limit.

## Tasks

- A (wave 1) — Added the parked status, outcome reporting, and wave eligibility checks. Reserved the `--replan` command-line mode for wave 2.
- B (wave 1) — Documented how to run a wave unattended, skip parked work, and record outcomes for the night script.
- C (wave 1) — Documented bounded re-planning for one feature and how unfinished tasks of a parked feature move to later waves.
- D (wave 2) — Implemented the unattended re-plan limit checker against a Git baseline, with 16 tests for allowed changes and violations.
- E (wave 2) — Documented parked statuses, unattended runs and how the status report finds eligible waves.

## Check

`python skills/wave-plan/scripts/test_status_check.py` → 54 tests OK. `status_check.py` exited 0 for both examples. The `--outcome` and `--gate 2` results for plan 1 matched the baseline. Tests added in `skills/wave-plan/scripts/test_status_check.py`.
