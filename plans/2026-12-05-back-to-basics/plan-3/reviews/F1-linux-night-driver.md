# F1 · Run a queue overnight and publish branches for review

- Branch: `feat/back-to-basics-p3/F1-linux-night-driver` · worktree: `D:/Documents/orbits/wave-method.worktrees/back-to-basics-p3-F1`
- 👀 review since 2026-12-05 05:21

## Essence

Before, every wave of a queued plan had to be launched by hand. Once merged, one command (or a systemd timer) on a
Linux host runs the queued plans overnight in fresh, confined Claude sessions with time and spending caps, re-plans a
failed feature at most once, parks it if it fails again, and pushes branches for the morning review without merging
anything into main.

## How to test

1. In PowerShell run `wsl -d Ubuntu --cd D:\Documents\orbits\wave-method.worktrees\back-to-basics-p3-F1 -- python3 -B -m unittest discover -s night/tests -p test_night.py -k test_two_plans -v` (a stand-in Claude, no paid calls) → the two-plan night scenarios end in OK: in the main one there are five calls and one re-plan, the first plan's first feature is parked, two others are ready for review, and main is unchanged on a local bare origin.
2. On a prepared Linux host (config copied from `night/night.conf.example`) run `bash night/run.sh /etc/wave-night/night.conf` outside the night window → it says "outside the night window", launches nothing and exits 0.
3. Remove `node` from PATH in that config and run again → "missing required executable: node (PATH=…)", exit 2, no model call.
4. Start a second run while one is working → the second says another run holds the lock and exits 2.

## Worth a look

- The real Claude CLI has never run under these settings; every run used a stand-in. Make the first real night a watched one with a small BUDGET_USD (I5).
- A green GitHub release check would not prove isolation: its runner lacks bubblewrap, so those tests are skipped (I11).
- Two defects of the first wave showed up on real Linux and were fixed in this wave: paths beside the allowed folders were writable inside the sandbox (the host files stayed unchanged), and the probe would have refused every real host because `socat` rejects `--version` (I3, I10).
- Choices where the design was silent: a main that changed during recovery counts as a safety violation (no more calls, no push); an internal failure to launch a session stops the night with exit 2; plans whose branches could not be checked are not published after a restart; credential files are recognised only by the names `.netrc`, `.git-credentials` and `.credentials.json`, and a password in the origin push URL is refused.

## Tasks

- A (wave 1) — Added confined Claude sessions, offline checks and bounded transport and cost parsing. Fixed in wave 2 (69cb1fc): writes beside the allowed folders are refused inside the sandbox, and the probe works with the real `socat`.
- B (wave 1) — Added safe branch synchronization, dependency path guards and explicit review-ref publication.
- C (wave 1) — Added an atomic journal, overnight window and deterministic next-action selection.
- D (wave 1) — Added a scripted fake CLI and isolated Git fixtures with a real checker and local bare origin.
- E (wave 2) — Joined the night run into one command: it reads one config file, checks the environment, runs the waves of the queued plans in order, re-plans a failed feature at most once, does not repeat committed work after an interruption and publishes only checked branches.
- F (wave 2) — Added an example config, an example queue, a systemd service and a timer for the nightly start; nothing is installed or enabled.
- G (wave 2) — A night over two queued plans is now tested end to end, including inside real isolation, and the release check on GitHub runs all night tests.

## Check

At `e2a5f39`: `python -B skills/wave-plan/scripts/test_status_check.py`, `status_check.py` on both examples and
`python -B -m unittest discover -s night/tests -v` → all exit 0 on Windows (52 of 55 night tests are skipped there)
and, with `python3`, on WSL Ubuntu 24.04 with bubblewrap 0.9.0 (55 of 55 night tests pass, none skipped); `bash -n`
is clean on `night/*.sh` and `night/night.conf.example`. Tests added or changed: `night/tests/test_driver.py`,
`night/tests/test_night.py`, `night/tests/test_session.py`.
