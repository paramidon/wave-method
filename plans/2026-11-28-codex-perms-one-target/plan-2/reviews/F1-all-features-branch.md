# F1 · One branch gathers all autonomous work

- Branch: `feat/codex-perms-one-target-p2/F1-all-features-branch` · worktree: `D:\Documents\orbits\wave-method.worktrees\codex-perms-one-target-p2-F1`

## How to test

- A: none
- B: run `python skills/wave-plan/scripts/status_check.py <folder>` on a plan folder whose README has `- Flow: autonomous · target: integration/all-features` → one `flow-target` line saying that the branch gathers every integration branch; with the target `integration/all-features-x` → no line
- C: run an autonomous wave in a repository without `integration/<name>` → `integration/all-features` appears with its worktree, `integration/<name>` starts from it, the report has `All features:` lines after `Flow:` and offers `git merge --no-ff integration/all-features`
- D: run `/wave-triage flow autonomous <list>` where an `integration/<x>` branch has commits that `main` lacks → `integration/all-features` appears before the code is read and the answer ends with an `All features:` line
- E: run `/wave-status` in a repository with an `integration/<x>` branch → a block `## integration/all-features`; before the first sync it says `not created yet` and lists the branch under `Not gathered`
- F: open README, "Overnight runs (autonomous flow)" → a subsection "All features in one branch", and "In the morning" uses `integration/all-features`
- G: open `docs/rehearsals/all-features.md` → six scenarios, each with the result pass

## Tasks

- A (wave 1) — The shared reference of the skills now describes the branch `integration/all-features`, which gathers every integration branch of a repository, and how it is synced; by that rule a new integration branch starts from it and the user reviews and merges it into `main`.
- B (wave 1) — The status check now refuses a plan that names `integration/all-features` as its target.
- C (wave 2) — In autonomous flow `wave-run` syncs `integration/all-features` before it creates a missing integration branch and at the end of a run; its reports print the `All features:` lines and the next command offers to merge that branch when it holds the integration branch.
- D (wave 2) — In autonomous flow `wave-plan` and `wave-triage` sync `integration/all-features`; triage reads the code from it, and `all-features` can no longer be an index topic or a plan slug.
- E (wave 2) — `wave-status` shows what `integration/all-features` holds, what is not gathered, who holds its claim and what to merge; `wave-auto` names the branch.
- F (wave 2) — The README, the examples and the changelog explain that the user tests `integration/all-features` and merges it into `main`.
- G (wave 2) — A rehearsal record shows that the git commands of the sync work in the six acceptance scenarios.
