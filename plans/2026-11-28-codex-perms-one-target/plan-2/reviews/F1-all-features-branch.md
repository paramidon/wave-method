# F1 · One branch gathers all autonomous work

- Branch: `feat/codex-perms-one-target-p2/F1-all-features-branch` · worktree: `D:\Documents\orbits\wave-method.worktrees\codex-perms-one-target-p2-F1`

## How to test

- A: none
- B: run `python skills/wave-plan/scripts/status_check.py <folder>` on a plan folder whose README has `- Flow: autonomous · target: integration/all-features` → one `flow-target` line saying that the branch gathers every integration branch; with the target `integration/all-features-x` → no line

## Tasks

- A (wave 1) — The shared reference of the skills now describes the branch `integration/all-features`, which gathers every integration branch of a repository, and how it is synced; by that rule a new integration branch starts from it and the user reviews and merges it into `main`.
- B (wave 1) — The status check now refuses a plan that names `integration/all-features` as its target.
