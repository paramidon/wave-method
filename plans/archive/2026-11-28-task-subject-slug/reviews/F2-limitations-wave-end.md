# F2 · README Limitations agree about the end of a wave in Codex

- Branch: `feat/task-subject-slug/F2-limitations-wave-end` · worktree: `D:\Documents\orbits\wave-method.worktrees\task-subject-slug-F2`
- 👀 review since 2026-11-28 15:59

## Essence

Before, README "Limitations" said both that the end of a wave in Codex is not verified and that Codex ran a wave up to
the merge. Now it says which Codex run did not reach the end of a wave (the one with the permission profile) and which
one did (default permissions).

## How to test

1. Read README "Limitations", the `wave-auto` bullet → one list item; only the run with the permission profile is
   called not verified to the end of a wave, and the run with default permissions ran a one-task wave to its end.

## Worth a look

nothing

## Tasks

- B (wave 1) — rewrote the `wave-auto` bullet of README "Limitations" so that its statements about Codex agree.

## Check

`git diff --check main` → no output; 43 tests OK; `status_check.py` on `examples/*/` → no output; the checks of
`solutions/lite.md` P2 hold; tests added or changed: none
