# F1 · One branch gathers all autonomous work

- Branch: `feat/codex-perms-one-target-p2/F1-all-features-branch` · worktree: `D:\Documents\orbits\wave-method.worktrees\codex-perms-one-target-p2-F1`
- 👀 review since 2026-11-29 00:42

## Essence

Before, the autonomous work of each list stayed in its own `integration/<topic>` branch and a new list was planned against `main` only. After the merge every integration branch is gathered into `integration/all-features`, new integration branches start from it, and you test that one branch and merge it into `main` yourself.

## How to test

1. In a repository that has an `integration/<topic>` branch with commits not in `main`, install this branch's skills (`install.ps1 -Target <repository>`) and run `/wave-status` → a block `## integration/all-features` says `not created yet` and lists that branch under `Not gathered`.
2. Run any autonomous step that writes (the next wave of that index, or `/wave-auto <a small list>`) → its report has `All features: integration/all-features <hash> — brought in integration/<topic>`, and `/wave-status` then shows `Not gathered: none`.
3. Plan a new list in autonomous flow there → the new `integration/<new topic>` already contains the older list's work.
4. In a scratch repository where `main` changed differently a line that an integration branch changed, start a new autonomous plan → `Stop target-conflict` names the file and the `integration-all-features` worktree, and `git branch` lists no new integration branch; after you resolve and commit there, the same command goes on.
5. Open `docs/rehearsals/all-features.md` → scenarios 1–9 and one extra check, each with the result pass.

## Worth a look

- A conflict between `main` and the gathered work now stops a run (your decision of 2026-11-28); you resolve it in the `integration-all-features` worktree.
- Every `integration/*` branch is gathered, old ones too (the game repository's `integration/burger-truck-prologue` on its first autonomous run). Renaming a branch outside `integration/` keeps it out.
- No skill was run end to end: only the git commands were rehearsed, in Git Bash.

## Tasks

- A (wave 1) — The shared reference of the skills now describes the branch `integration/all-features`, which gathers every integration branch of a repository, and how it is synced; by that rule a new integration branch starts from it and the user reviews and merges it into `main`.
- B (wave 1) — The status check now refuses a plan that names `integration/all-features` as its target.
- C (wave 2) — In autonomous flow `wave-run` syncs `integration/all-features` before it creates a missing integration branch and at the end of a run; its reports print the `All features:` lines and the next command offers to merge that branch when it holds the integration branch.
- D (wave 2) — In autonomous flow `wave-plan` and `wave-triage` sync `integration/all-features`; triage reads the code from it, and `all-features` can no longer be an index topic or a plan slug.
- E (wave 2) — `wave-status` shows what `integration/all-features` holds, what is not gathered, who holds its claim and what to merge; `wave-auto` names the branch.
- F (wave 2) — The README, the examples and the changelog explain that the user tests `integration/all-features` and merges it into `main`.
- G (wave 2) — A rehearsal record shows that the git commands of the sync work in the six acceptance scenarios.
- H (wave 3) — A run that would create an integration branch while `main` conflicts with the gathered work stops, removes the branch it just made and says where to resolve; a stop report lists the `All features:` lines; the merged-feature check also looks at `main`.
- I (wave 3) — `wave-status` prints the command that releases a left-over all-features claim, also when there are no plans.
- J (wave 3) — The README keeps the six auto-approval conditions in their section and shows one picture around `integration/all-features`.
- K (wave 3) — The rehearsal record shows that the conflict stop, the run after resolving it and the merged-feature check work as written.

## Check

Green on eeb00e0 with `main` 69f853a in the branch: `test_status_check.py` 46 OK, `test_layout.py` 7 OK, examples' status checks print nothing, `git diff --check main` clean.
