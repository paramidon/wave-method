# F1 · A task-mode session gets the commit rules even when its reads are cut

- Branch: `feat/task-mode-commit-rules/F1-task-mode-commit-rules` · worktree: `D:\Documents\orbits\wave-method.worktrees\task-mode-commit-rules-F1`

## How to test

- B: read `skills/wave-run/SKILL.md` right before "Layout" and the "Task mode" row of step 4 -> a task-mode session is
  sent to `task-mode.md` first, and the row says the two copies of the commit rules change together.

## Tasks

- B (wave 1) — the top of `SKILL.md` now sends a task-mode session to `task-mode.md` first.
