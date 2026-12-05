# F1 · Run a queue overnight and publish branches for review

- Branch: `feat/back-to-basics-p3/F1-linux-night-driver` · worktree: `D:/Documents/orbits/wave-method.worktrees/back-to-basics-p3-F1`

## How to test

- A: Run `python3 -B -m unittest discover -s night/tests -p test_session.py -v` on Linux with bubblewrap to check isolation, allowed Git writes and fail-closed behavior.
- B: Run `python3 -B -m unittest discover -s night/tests -p test_git.py -v` to check sync, guards and publication against local bare repositories.
- C: Run `python3 -B -m unittest discover -s night/tests -p test_state.py -v` to check the overnight window, journal replay and parking decisions.
- D: Run `python3 -B -m unittest discover -s night/tests -p test_fixtures.py -v` to check that the scripted fake commits in attached worktrees for two plans and rejects an unexpected prompt.

## Tasks

- A (wave 1) — Added confined Claude sessions, offline checks and bounded transport and cost parsing.
- B (wave 1) — Added safe branch synchronization, dependency path guards and explicit review-ref publication.
- C (wave 1) — Added an atomic journal, overnight window and deterministic next-action selection.
- D (wave 1) — Added a scripted fake CLI and isolated Git fixtures with a real checker and local bare origin.
