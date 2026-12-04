# F1 · Skills back at v2.12.0 with eleven kept fixes; triage and planning cut vertical slices

- Branch: `feat/back-to-basics-p1/F1-back-to-four-skills` · worktree: `D:\Documents\orbits\wave-method.worktrees\back-to-basics-p1-F1`

## How to test

- B: none
- C: `git grep -c "Codex runs only" -- README.md` → 1; `skills/wave-status/SKILL.md` has the rule about prunable
  worktrees; `.claude-plugin/plugin.json` has a description without `wave-auto` and still version 2.15.0.
- D: open `skills/wave-plan/CHANGELOG.md` → above the v2.15.0 entry there is an "Unreleased" entry saying the skills
  go back to v2.12.0 and the next release is v3.0.0.

## Tasks

- B (wave 1) — The planning skill's shared reference, its status check script with tests and the release workflow are
  back at v2.12.0 with the five kept fixes; the split reference files and `test_layout.py` are gone.
- C (wave 1) — Triage, status, the examples' index, README, CONTRIBUTING, installers and the marketplace manifest are
  back at v2.12.0 with four small kept fixes; the `wave-auto` skill, example 03 and `docs/rehearsals/` are gone.
- D (wave 1) — The changelog describes the rollback to v2.12.0 and lists the kept fixes; acceptance tests 1–8 of P1
  held.
