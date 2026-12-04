# F1 · Skills back at v2.12.0 with eleven kept fixes; triage and planning cut vertical slices

- Branch: `feat/back-to-basics-p1/F1-back-to-four-skills` · worktree: `D:\Documents\orbits\wave-method.worktrees\back-to-basics-p1-F1`
- 👀 review since 2026-12-05 02:39

## Essence

Before: five skills, with an autonomous flow and integration branches all over them, and a triage that could cut a
dependent group so that its second half waited a day for a review. After: the four skills of v2.12.0 plus eleven kept
fixes; triage and planning cut vertical slices, keep dependent work together, and the triage answer ends with a night
schedule.

## How to test

1. List the folders in `skills/` of the branch → `wave-plan`, `wave-run`, `wave-status`, `wave-triage`; no
   `wave-auto`.
2. Run `wave-triage`, read from the branch's skill files, on a list with dependent problems → dependent problems share
   a part, and the answer ends with `Tonight: part …` and, when a part waits for a merge,
   `After part <K> is merged: part …`.
3. Open `skills/wave-plan/SKILL.md`, step 4 → "Vertical slices, not layers", and features whose code depends on each
   other are one feature unless the user asks to review one first.
4. Run `wave-run <plan folder> <N> task <ID>`, read from the branch's skill files, on a trial plan → the session reads
   `wave-run/task-mode.md` first and commits by its "Commit rules".
5. Run a trial wave whose task changes a file outside its `Files` cell → `problems.md` gets
   `out of scope: <paths> (<hashes>)` and the user is asked.

## Worth a look

- Breaking: the autonomous flow, `wave-auto`, integration branches, coordinated runs and the Codex model lookup are
  gone; a Codex session runs only `low` tasks. The next release is v3.0.0; `.claude-plugin/plugin.json` keeps version
  2.15.0 until the release workflow writes it.
- Never run live, accepted by the user on 2026-12-05: the restored `wave-run` (I1), the new cutting rules of
  `wave-triage` (I2) and of `wave-plan` (I3). The installed plugin is still 2.15.0, so a trial run has to read the
  skill files from the branch worktree.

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
- E (wave 2) — Triage cuts parts so that night runs do not wait on each other (dependent work in one part, vertical
  slices, a foundation first) and its answer ends with a night schedule; the README says so.
- F (wave 2) — Planning cuts features as vertical slices and keeps features whose code depends on each other in one
  feature unless the user asks to review one first; the changelog entry says so.

## Check

`python skills/wave-plan/scripts/test_status_check.py && for p in examples/*/; do python skills/wave-plan/scripts/status_check.py "${p%/}" || exit 1; done`
→ 21 tests OK, two examples exit 0 on `2e6c548`; acceptance tests 1–8 of P1 (test 5: 17 paths) and 1–4 of P7 hold;
tests added or changed: `skills/wave-plan/scripts/test_status_check.py`.
