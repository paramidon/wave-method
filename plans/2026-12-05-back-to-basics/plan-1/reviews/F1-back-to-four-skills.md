# F1 · Skills back at v2.12.0 with eleven kept fixes; triage and planning cut vertical slices

- Branch: `feat/back-to-basics-p1/F1-back-to-four-skills` · worktree: `D:\Documents\orbits\wave-method.worktrees\back-to-basics-p1-F1`

## How to test

- A: run `/wave-run <plan folder> <N> task <ID>` on a trial plan → the session reads `wave-run/task-mode.md` first and
  commits by its "Commit rules"; run a wave whose task changes a file outside its `Files` cell → `problems.md` gets
  `out of scope: <paths> (<hashes>)` and the user is asked.
- B: none
- C: `git grep -c "Codex runs only" -- README.md` → 1; `skills/wave-status/SKILL.md` has the rule about prunable
  worktrees; `.claude-plugin/plugin.json` has a description without `wave-auto` and still version 2.15.0.
- D: open `skills/wave-plan/CHANGELOG.md` → above the v2.15.0 entry there is an "Unreleased" entry saying the skills
  go back to v2.12.0 and the next release is v3.0.0.

## Tasks

- A (wave 1) — The `wave-run` skill is back at v2.12.0 (no autonomous flow, no coordinated runs) and keeps the chosen
  later fixes (task commit rules, the scope, byte order mark, commit subject and model trailer checks, the parallel
  limit, the merge record). Not exercised in a live wave run: accepted by the user on 2026-12-05.
- B (wave 1) — The planning skill's shared reference, its status check script with tests and the release workflow are
  back at v2.12.0 with the five kept fixes; the split reference files and `test_layout.py` are gone.
- C (wave 1) — Triage, status, the examples' index, README, CONTRIBUTING, installers and the marketplace manifest are
  back at v2.12.0 with four small kept fixes; the `wave-auto` skill, example 03 and `docs/rehearsals/` are gone.
- D (wave 1) — The changelog describes the rollback to v2.12.0 and lists the kept fixes; acceptance tests 1–8 of P1
  held.
