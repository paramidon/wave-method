# F1 · One morning report per night, led by what needs you, and a README guide to the night run

- Branch: `feat/back-to-basics-p4/F1-morning-report-guide` · worktree: `D:/Documents/orbits/wave-method.worktrees/back-to-basics-p4-F1`
- 👀 review since 2026-12-05 14:52

## Essence

The night driver produces one Markdown report per night and puts parked features and stops first. The README guides operators through Linux setup, the first night, and morning review and merge from their own clone.

## How to test

1. Run `python -B night/tests/test_report.py sample` → the report starts with `needs attention`, lists parked F1 and I2 first, then shows features ready for review, both merge commands, and a table of five calls.
2. With a separate writable `REPORT_DIR`, run the driver during the night window → `<YYYY-MM-DD>.md` appears and the service log has `night report:` lines. Restart the same night → the same file is rewritten.
3. Open `Night runs on Linux` and `In the morning` in the README → the guide covers setup and the first watched night, then shows the report sections, how to fetch ready branches, and what to do with parked features.

## Worth a look

A missing report directory leaves the report in the log and turns an otherwise successful run into exit 1. Leaving `REPORT_DIR` empty sends the report to the log only.

## Tasks

- A (wave 1) — Added the morning Markdown report with issues that need attention, features ready for review, branch publication and call costs. The `--out` option saves the report atomically.
- C (wave 1) — Documented setup and the first night run on Linux and clarified which branches the night driver publishes.
- B (wave 2) — Wired the renderer into night-run exits and the service log, added optional file output, and covered the six driver acceptance scenarios.
- D (wave 2) — Documented how to read the morning report, update a planning clone, and review or re-plan features. Added the night suite to contributor checks.

## Check

- `python -B skills/wave-plan/scripts/test_status_check.py` → 54 passed. Both example plans passed `status_check.py`.
- `python -B -m unittest discover -s night/tests` on Windows → 12 passed, 56 Linux-only tests skipped.
- `python3 -B -m unittest discover -s night/tests -v` in WSL Ubuntu → 68 passed, no skips. Driver coverage in `night/tests/test_driver.py` and `night/tests/test_night.py` includes report output, restart, and failure paths.
- `python -B night/tests/test_report.py sample`, documentation checks, and `git diff --check` passed. The documented tracking fast-forward and feature fetch were verified against a local Git fixture.
