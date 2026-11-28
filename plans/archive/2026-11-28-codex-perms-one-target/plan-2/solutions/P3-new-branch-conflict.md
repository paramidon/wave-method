# P3. A conflict between the main branch and gathered work leaves a half-made integration branch

User problem: a run that creates an integration branch while `main` conflicts with the work gathered in
`integration/all-features` stops, leaves the new branch behind and does not say where to resolve it (I2) · feature F1

## Cause

`skills/wave-run/autonomous.md`, "Integration target", step 2: item 1 syncs and creates `integration/<name>` from
`integration/all-features`. The sync cannot bring `<main branch>` in when it conflicts there (it aborts that merge and
reports it), so item 2 merges `<main branch>` into the new branch, hits the same conflict and stops `target-conflict`.
The new branch and its worktree stay, and the `next:` of the stop (`skills/wave-run/SKILL.md`, "Stops") names only
`integration/<name>`. A later run finds the branch, so resolving in `integration/all-features` alone no longer helps.

Reproduced on 2026-11-28 in a scratch repository (git 2.52 on Windows): `main` and `integration/alpha` change the same
line; the all-features branch holds alpha; `git merge --no-ff main` there exits 1 with `a.txt` unmerged; a branch made
from `integration/all-features` gives the same conflict when `main` is merged into it. After `git merge --abort`,
`git worktree remove` and `git update-ref -d refs/heads/integration/beta <oid>` exited 0 and left no branch and no
worktree. After the conflict was resolved and committed in the all-features worktree,
`git merge-base --is-ancestor main integration/all-features` exited 0.

## Approach

**Decided by the user on 2026-11-28:** the run stops, and nothing half-made stays behind. A new list is never planned
without the work already gathered. Not chosen: creating the branch from `<main branch>` and going on (the user would
not lose the night, but the list could implement again what is already there).

So the stop stays `target-conflict`, as it is for an existing integration branch that conflicts with `<main branch>`.
Only a branch that this run has just created from `integration/all-features` is removed again, and the stop line names
the place to resolve: the worktree of `integration/all-features`. Once the user resolved and committed there, the same
command syncs, creates the branch from a head that already holds `<main branch>`, and goes on.

Removing the branch loses nothing: it was created by this run, its head is still the commit it started from (the merge
was aborted), and `git update-ref -d` with that commit as expected old value deletes it only while that holds. Not
chosen: testing for the conflict before creating the branch (`git merge-tree --write-tree` needs git 2.38, which the
skills do not require).

The sync itself is unchanged and still never stops a run (`solutions/P2-all-features-branch.md`, "Approach" 4). This
stop comes from creating a branch that cannot hold both sides.

## Model/API changes

Text contracts, verbatim:

- Stop line:
  `Stop target-conflict: <main branch> conflicts with integration/all-features in <files> — next: in <all-features worktree> run git merge --no-ff <main branch>, resolve and commit, then run the same command again`
  `<files>`: the paths of `git diff --name-only --diff-filter=U`, separated by commas. `<all-features worktree>`: the
  path that `git worktree list --porcelain` gives for `refs/heads/integration/all-features`; with none, `next:` first
  says `git worktree add ../<repo-folder>.worktrees/integration-all-features integration/all-features`.

## Algorithm

In "Integration target", step 2, item 2, after a conflict, when item 1 of this run created the branch from
`integration/all-features`:

1. keep the files of `git -C <integration worktree> diff --name-only --diff-filter=U`;
2. `git -C <integration worktree> merge --abort`;
3. take `<oid>` = `git rev-parse integration/<name>`;
4. from outside that worktree: `git worktree remove <integration worktree>`, then
   `git update-ref -d refs/heads/integration/<name> <oid>`;
5. stop `target-conflict` with the line above; the claim is released as for every stop after it.

A branch that existed before the run, or one created from `<main branch>` because `integration/all-features` does not
exist, is handled as before. `wave-plan` reaches the same step through check 4 of "Chained parts and the integration
branch", so it needs no text of its own for this.

## Invariants and limits

- After this stop there is no `refs/heads/integration/<name>` and no worktree of it; `<main branch>`, the main
  checkout, other integration branches and `integration/all-features` (beyond what the sync gathered) are unchanged.
- Never `git branch -D` and never `git reset` for this.
- `wave-auto` ends the whole run on `target-conflict` (`skills/wave-auto/SKILL.md`, "Results of steps"): intended, the
  user has to resolve before any new integration branch can be made.
- A run killed between creating the branch and removing it leaves the branch; the next run finds it and stops
  `target-conflict` with the old `next:` (merge it yourself), as before this change.

## Acceptance tests

Run in a scratch repository outside this one (record `docs/rehearsals/all-features.md`, scenarios 7 and 8):

7. **Conflict at creation.** `main` and `integration/alpha` change the same line differently; a first sync gathered
   alpha. Then "Integration target", step 2, for `integration/beta` → the sync line names `conflicts: main: <file>`;
   the stop line names `<file>` and the all-features worktree; `git for-each-ref refs/heads refs/wave-method` shows no
   `integration/beta` and no claim; `git worktree list` shows no `integration-beta`; the heads of `main`,
   `integration/alpha` and `integration/all-features` are the ones after the sync.
8. **Resolved, run again.** In the all-features worktree `git merge --no-ff main`, resolve, commit; then step 2 again
   → `integration/beta` exists, `git merge-base --is-ancestor main integration/beta` and the same for
   `integration/alpha` exit 0, and `git log --format=%s integration/beta` has no `Integration beta: bring in main`.
