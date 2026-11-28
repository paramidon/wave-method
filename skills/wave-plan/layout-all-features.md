# The all-features branch

Part of the shared reference of the wave skills (`wave-plan/layout.md`, "Files of this reference").

## All-features branch

In autonomous flow every integration branch of the repository is also gathered into one branch,
`integration/all-features`, in the worktree `../<repo-folder>.worktrees/integration-all-features` ("Names"). The user
tests all autonomous work there at once and merges that one branch into `<main branch>`. The per-index integration
branches and the feature, task and tracking branches stay as they are ("Integration target").

- It receives only `merge --no-ff` of `<main branch>` and of the integration branches `integration/<name>`, by
  "All-features sync" below. Nothing is committed on it directly, and no skill merges it into `<main branch>`: the user
  does, with `git merge --no-ff integration/all-features` in the main checkout.
- It is never a plan's target, and `all-features` is never an index topic or a plan slug ("Names"); the status check
  reports `flow-target` for `target: integration/all-features` ("Statuses").
- A missing integration branch is created from it ("Integration target"), so a new index is triaged, planned and run
  against the work merged there but not yet in `<main branch>`. One conflict stops the run that creates it:
  `<main branch>` against work gathered here, which a new branch cannot hold both of; the run removes the branch it just
  made and stops `target-conflict` (`wave-run/autonomous.md`, "Integration target", step 2), and the user resolves it
  once in this branch's worktree. An existing integration branch is not refreshed from it: it receives only
  `<main branch>`, as before.
- Every branch `integration/<x>` is gathered, also one made before this rule. To keep a branch out, rename it outside
  `integration/` (`git branch -m integration/<x> old/<x>`).
- Manual flow never creates or changes it; a merge into `<main branch>` reaches it with the next sync.
- To test it in the main checkout, check it out there only while no autonomous run goes: a sync skips a branch that is
  checked out elsewhere. Its worktree is always there to test in.

Runs that sync it, each once, at the point named:

| Run | When |
|---|---|
| `wave-run` in autonomous flow: a wave, the merge form | after its last write to the integration worktree, before it releases its target claim (`wave-run/autonomous.md`, "Integration target", step 3) |
| `wave-run` and `wave-plan` in autonomous flow, the integration branch missing | right before they create it (`wave-run/autonomous.md`, "Integration target", step 2) |
| `wave-plan` in autonomous flow of planning: a new plan, a re-plan | after its merge into the integration worktree, before it releases its target claim (`wave-plan` step 9) |
| `wave-triage` in autonomous flow of planning: a full run, the `ask` form | before it reads project code (`wave-triage`, "Flow of planning") |

A sync never stops a run and never changes its outcome or a status: what it could not do is the `All features:` line
of the run's report. `wave-status` shows what is not gathered yet.

## All-features sync

`<af>` is `integration/all-features`, `<af worktree>` its worktree, `<owner>` the plan slug of the run, or
`<topic>-triage` for `wave-triage`.

1. **Claim.** Take `refs/wave-method/claims/integration/all-features` as "Target claim" takes a target claim, holder
   line `<owner> sync <YYYY-MM-DD HH:MM> run <token>`, with the run's token (a run without one chooses it as that
   section says). Refused → `All features: not synced — claimed by <holder line>`; the sync ends, nothing written.
   Nobody waits for this claim. From here on every end of the sync releases it first
   (`git update-ref -d refs/wave-method/claims/integration/all-features "<oid>"`).
2. **Checks.** The sync ends with `All features: not synced — <reason>` when `git worktree list --porcelain` shows
   `refs/heads/<af>` at a path other than `<af worktree>` (`checked out at <path>`); `<af worktree>` exists and is not
   a worktree of this repository (`<path> is not a worktree of this repository`); or `<af worktree>` exists and is not
   on `<af>` (`worktree not on integration/all-features`), has tracked changes
   (`git -C <af worktree> status --porcelain --untracked-files=no` prints a line: `worktree has tracked changes`) or
   an unfinished merge (`git -C <af worktree> rev-parse -q --verify MERGE_HEAD` succeeds:
   `worktree has an unfinished merge`).
3. **Branch.** Missing: `git worktree add -b <af> <af worktree> <main branch>`. Without a worktree:
   `git worktree add <af worktree> <af>`.
4. **Sources**, in this order: `<main branch>`, then every branch that
   `git for-each-ref --format="%(refname:short)" --sort=refname refs/heads/integration/` prints, except `<af>`. For
   each source `<src>` for which `git merge-base --is-ancestor <src> <af>` fails:
   `git -C <af worktree> merge --no-ff <src> -m "All features: bring in <src>"`. A conflict: keep the files that
   `git -C <af worktree> diff --name-only --diff-filter=U` prints, run `git -C <af worktree> merge --abort`, and go on
   with the next source. Never resolve a conflict, stage, reset or commit anything else in `<af worktree>`.
5. **Release** the claim.
6. **Line** for the run's report:
   `All features: integration/all-features <short head> — brought in <sources, or "nothing new"> · conflicts: <src>: <files>; …`,
   the conflicts part only when there is one. The user resolves a conflict: in `<af worktree>`,
   `git merge --no-ff <src>`, resolve, commit; until then every sync reports it again.

In Codex a refused git write is run again escalated ("Git writes in Codex"); refused again → release the claim when
this run holds it, and the line is `All features: not synced — git write refused: <path>`. The run goes on.
