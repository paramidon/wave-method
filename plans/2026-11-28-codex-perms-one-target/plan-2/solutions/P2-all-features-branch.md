# P2. One extra branch that collects every autonomously merged feature of the repository

User problem: one more branch, besides the per-index integration branches, ends up holding all autonomously merged
work of the repository; the user tests it in the morning and merges it into `main` themself; new lists see what is
already in it · feature F1

## Cause

The integration branch is keyed to one index (`integration/<topic>`) or one raw-list plan (`integration/<slug>`):
`skills/wave-plan/layout-integration.md`, "Integration target" (created from the head of `<main branch>`, receives
only `merge --no-ff`), `skills/wave-run/autonomous.md:59-66` (step 2 creates it from `<main branch>`). Nothing gathers
several of them, and a new index gets a new integration branch from `<main branch>`, so it cannot see features that
sit only in an earlier integration branch. In the user's game repository `integration/burger-truck-prologue` holds 26
commits not in `main`; a new list started with `wave-auto` would have been triaged and planned against `main`.

## Approach

Add one branch, `integration/all-features`, and one idempotent procedure, the **sync**, that brings `<main branch>`
and every other `integration/*` branch into it with `merge --no-ff`. Keep everything else as it is: per-index
integration branches, feature, task and tracking branches, claims, auto-approval.

1. **Who and when.** Every run that already writes an integration worktree in autonomous flow syncs once at its end,
   while it still holds its target claim: a `wave-run` wave or merge form, a `wave-plan` new plan or re-plan. Two more
   points need it earlier: right before an integration branch is created (so the new branch starts from an
   up-to-date all-features branch), and an autonomous `wave-triage` before it reads code (so triage judges against
   that code; this is also where the migration of an old repository happens on its first autonomous list).
   Not chosen: a sync after each feature merge (several syncs per run for no gain; the run's end is enough, because
   the user only looks in the morning) and a separate command or step (the user would have to remember it; nothing
   runs it unattended).
2. **Idempotent gathering.** The sync does not track what it did: for each source it asks git whether the source is
   already an ancestor of `integration/all-features` and merges it when it is not. So any sync catches up every
   branch, the migration of an existing integration branch (the cozy-butcher case) needs no special step, and a sync
   that was skipped (claimed, checked out elsewhere) is made good by the next one.
3. **New integration branches start from it.** "Учесть уже реализованное": `integration/<topic>` is created from
   `integration/all-features` (after a sync), so the plans of a new index see every feature merged there but not yet
   in `main`. An integration branch that already exists is not refreshed from it (it keeps receiving only
   `<main branch>`): refreshing would carry other indexes' work and conflicts into every per-index branch, and the
   user asked that the existing flow stay as it is.
4. **Never blocks.** A sync never stops a run and never changes statuses: a claim held by another sync, the branch
   checked out in the main checkout (the user tests there in the morning), a dirty worktree or a merge conflict only
   produce one `All features:` line in the run's report, and `wave-status` shows what is not gathered. The run's own
   work is already safe in its integration branch.
5. **Its own claim.** Two runs of different indexes may finish at the same time and both sync, so the sync takes its
   own claim ref `refs/wave-method/claims/integration/all-features` with the mechanics of "Target claim". Nobody waits
   for it: refused means skipped. A run takes it only while it holds its own target claim (or, in `wave-triage`, no
   claim), and never the other way round, and nobody waits, so there is no deadlock.
6. **Name.** `integration/all-features`, kebab-case like every branch the skills create, under `integration/` so the
   existing views (`git branch --list "integration/*"`, the navigator's sources) find it. `all-features` is reserved:
   never an index topic, a plan slug or a plan's `target:`; the status check refuses that target.

Verified in a scratch repository on 2026-11-28 (git 2.52 on Windows): a sync created the branch from `main` and
merged an existing `integration/alpha`; a branch `integration/beta` created from it contained alpha's change; a later
sync merged a new alpha commit, hit a conflict with beta, listed `a.txt` from `git diff --name-only --diff-filter=U`,
and after `git merge --abort` the worktree had no tracked change and no `MERGE_HEAD`.

## Model/API changes

No code API. Text contracts, verbatim:

- Branch `integration/all-features`, worktree `../<repo-folder>.worktrees/integration-all-features`.
- Claim ref `refs/wave-method/claims/integration/all-features`, holder line
  `<owner> sync <YYYY-MM-DD HH:MM> run <token>`; `<owner>` is the run's plan slug, or `<topic>-triage` for
  `wave-triage`; `<token>` the run's token ("Target claim").
- Merge message of the sync: `All features: bring in <src>`.
- Report line of the sync (one line), one of:
  - `All features: integration/all-features <short head> — brought in <src>, <src> · conflicts: <src>: <file>, <file>; <src>: <file>`
    (`brought in nothing new` when nothing was merged; the ` · conflicts: …` part only when there is one);
  - `All features: not synced — <reason>`, `<reason>` one of `claimed by <holder line>`,
    `checked out at <path>`, `<path> is not a worktree of this repository`, `worktree not on integration/all-features`,
    `worktree has tracked changes`, `worktree has an unfinished merge`, `git write refused: <path>`.
- Layout sections (new file `skills/wave-plan/layout-all-features.md`): "All-features branch", "All-features sync".
- Status check: `flow-target` also for any plan (index part or raw list) whose `target:` is
  `integration/all-features`, message `integration/all-features gathers every integration branch and is never a
  plan's target`; a plan of an index part with that target gets this one line only, not also the topic line.
- `wave-status`: a block `## integration/all-features` and, in a plan's `Integration:` line, the part
  ` · in integration/all-features` or ` · not in integration/all-features yet`.

## Algorithm

### Text of `skills/wave-plan/layout-all-features.md`

Write this file (task A), adjusted only where the existing files force it:

````markdown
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
  against the work merged there but not yet in `<main branch>`. An existing integration branch is not refreshed from
  it: it receives only `<main branch>`, as before.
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
````

The section names "All-features branch" and "All-features sync" are new rows of the table "Files of this reference"
of `layout.md`. The file stays far below the 16000-byte limit of `test_layout.py`.

### Edits of the other layout files (task A)

- `layout.md`:
  - "Files of this reference": a row `` | `layout-all-features.md` | All-features branch · All-features sync | ``,
    after the row of `layout-integration.md`.
  - "Who reads what", second table: `wave-run` coordinator, "Only when": `autonomous flow or the flow form:
    layout-integration.md, layout-all-features.md`; `wave-plan` and `wave-triage` coordinator: `autonomous flow of
    planning: layout-integration.md, layout-all-features.md`; `wave-status`, "Always": add
    `layout-all-features.md`. `wave-auto` coordinator and task-mode session: unchanged.
  - "Names": the `<name>` bullet ends with: `` `all-features` is never a `<name>`: `integration/all-features` gathers
    every integration branch ("All-features branch"). `` A table row after the integration row:
    `` | all features (autonomous flow) | `integration/all-features` | `../<repo-folder>.worktrees/integration-all-features` | ``.
- `layout-integration.md`, "Integration target":
  - first bullet: they create the integration branch, when it is missing, from the head of `integration/all-features`
    after a sync ("All-features sync"), or from the head of `<main branch>` when `integration/all-features` does not
    exist; the rest of the bullet (bring in `<main branch>`) stays.
  - the bullet "The user reviews it as one diff …" becomes: the user reviews and merges `integration/all-features`,
    which gathers every integration branch ("All-features branch"), as one diff
    (`git diff <main branch>...integration/all-features`, then `git merge --no-ff integration/all-features` in the main
    checkout); one integration branch alone can be reviewed and merged the same way. No skill merges either.
  - "Target claim", first paragraph: one sentence: the all-features claim of "All-features sync" works the same way,
    with its own ref.
- `layout-flow.md`, "Flow", the table: the `autonomous` row's "Merged into" cell becomes
  `the integration branch ("Integration target"), gathered into integration/all-features ("All-features branch")`.
- `layout-plans.md`, "Statuses", the status-check bullet: `flow-target` is reported for a plan of an index part whose
  `target:` is not `integration/<topic>`, and for any plan whose `target:` is `integration/all-features`.

### `wave-run` (task C)

`skills/wave-run/autonomous.md`, "Integration target":

- The merge-record paragraph (line 56-57): read `<main>` as `integration/<name>`; if that branch is missing and will be
  created, as `integration/all-features` when that branch exists, else `<main branch>`.
- Step 2, item 1 becomes: Branch missing: first `layout.md`, "All-features sync" (keep its `All features:` line for the
  report); then `git worktree add -b integration/<name> <integration worktree> integration/all-features`, or with
  `<main branch>` as the start point when `integration/all-features` does not exist. Branch without a worktree: as now.
- Step 3 becomes: right after the run's last write to the integration worktree (the end of "Auto-approval", in a wave
  and in the merge form), run `layout.md`, "All-features sync" and keep its `All features:` line for the report; then
  release the target claim. A run that ends with `Waiting: task mode …` neither syncs nor releases: it keeps the claim
  and marks it as waiting (as now); the resume syncs at its end. A stop after the claim releases it without a sync.
- "Report": `wave-run/report.md`: the `Flow:` line, the `All features:` lines and the "Auto-merged" section; no merge
  questions.

`skills/wave-run/report.md`:

- Wave report template: after `- Flow: <flow value>` a line `- <the All features: line of each sync of this run>`
  (autonomous flow only; one line per sync, in the order they ran: step 2 and step 3 may both sync).
- Sections table: a row after "Flow": `| All features | autonomous flow, a sync ran | each `All features:` line of
  this run's syncs (`layout.md`, "All-features sync"), verbatim, in the order they ran |`.
- The next-command table, the autonomous row becomes: `autonomous flow, integration/<name> has commits <main branch>
  lacks` → when `git merge-base --is-ancestor integration/<name> integration/all-features` succeeds: review
  `git diff <main branch>...integration/all-features`, then merge it yourself in the main checkout:
  `git merge --no-ff integration/all-features`; otherwise the current text for `integration/<name>`, followed by
  `(not in integration/all-features: see the All features line)`.
- Merge report template: the same `All features:` line after `- Flow: <flow value>`, autonomous flow only.

`skills/wave-run/SKILL.md` and `merge.md` are not changed: both reach the sync through `autonomous.md`.

### `wave-plan` and `wave-triage` (task D)

`skills/wave-plan/SKILL.md`:

- "Output": the plan slug must differ from every other plan slug … and is never `all-features` (`layout.md`,
  "All-features branch").
- Step 9, item 3, the autonomous paragraph: after the merge into `<main checkout>` (or after giving the merge command
  when the integration worktree was not ready), run `layout.md`, "All-features sync", then release the claim. The
  claim check before the merge stays.
- The answer, autonomous paragraph: say that the plan is on `integration/<name>` and, after a sync that brought it in,
  on `integration/all-features`, until the user merges that branch into `<main branch>`; print each `All features:`
  line of this run. A coordinated run returns its return line only (unchanged).

`skills/wave-triage/SKILL.md`:

- "Flow of planning", a new paragraph: in autonomous flow, before it reads project code (a full run: before step 2;
  the `ask` form: before its step 2), the run syncs `integration/all-features` (`layout.md`, "All-features sync"),
  `<owner>` = `<topic>-triage`. Then every step and form of this index (`cluster` and `finish` included) reads
  project code in the all-features worktree when it exists, synced or not, never in the triage worktree, which holds
  `<main branch>`: work merged into `integration/all-features` but not yet into `<main branch>` counts as existing
  code. The `All features:` line goes into the answer, after the assumed lines; a coordinated run returns its return
  line only.
- Step 4, the cluster subagent prompt list: one more item: `Autonomous flow: "Read project code in <absolute path of
  the all-features worktree>, not in the triage worktree."`, when that worktree exists.
- "Output": `<topic>` … unique in `plans/` …, and never `all-features` (`layout.md`, "All-features branch").

### `wave-status` and `wave-auto` (task E)

`skills/wave-status/SKILL.md`:

- "What to read", new item: `git for-each-ref --format="%(refname:short)" refs/heads/integration/`; when that prints
  `integration/all-features`: `git rev-list --count <main branch>..integration/all-features`, its worktree path from
  `git worktree list --porcelain` (the entry with `branch refs/heads/integration/all-features`), and for every other
  printed branch `<x>`: `git merge-base --is-ancestor <x> integration/all-features` and, when that fails,
  `git rev-list --count integration/all-features..<x>`; and `git cat-file -p
  refs/wave-method/claims/integration/all-features` when that ref exists.
- Report, the `Integration:` bullet: when the integration branch has commits and `integration/all-features` exists,
  append ` · in integration/all-features` or ` · not in integration/all-features yet`.
- Report, a new block, printed when `git for-each-ref` above printed any branch, after the triage blocks and before
  `## Index parts` (Template and "Before sending" updated to match):

  ```
  ## integration/all-features

  - Branch: <N> commits not in <main branch> · `<worktree path>` · or: not created yet
  - Not gathered: `integration/<x>` (<k> commits), … · or: none
  - Claimed by: <holder line>
  - Next: <see below>
  ```

  `Branch:` gives `no worktree` instead of the path when `git worktree list` has none, and `in <main branch>` when N
  is 0. `Not gathered:` lists every other integration branch that is not an ancestor, then, when there is one:
  `— the next autonomous run gathers them; one that conflicts is merged by hand in the worktree:
  git merge --no-ff <branch>`. `Claimed by:` only when the claim ref exists. `Next:` when N > 0: test in
  `<worktree path>`, review `git diff <main branch>...integration/all-features`, then merge it yourself in the main
  checkout: `git merge --no-ff integration/all-features`; when the branch is missing: `created by the next autonomous
  run`; when N is 0 and nothing is not gathered: `nothing to merge`.
- "Leftovers": the all-features claim ref exists → suggest
  `git update-ref -d refs/wave-method/claims/integration/all-features`, once the user is sure no run syncs (a sync
  takes seconds).
- "Next-command rules", rule 6: when `integration/<name>` is an ancestor of `integration/all-features`, review
  `git diff <main branch>...integration/all-features`, then merge it yourself: `git merge --no-ff
  integration/all-features`; otherwise as now.

`skills/wave-auto/SKILL.md`, "Hard rules", the bullet "Every step is in autonomous flow": features are auto-approved
into `integration/<topic>` (or `integration/<slug>`), which the steps that write it also gather into
`integration/all-features` (`wave-plan/layout.md`, "All-features branch"); `<main branch>` receives only the triage
index (step `triage-finish`). `skills/wave-auto/navigator.md` is not changed: its sources already include every
`integration/*` branch.

### Status check (task B)

`skills/wave-plan/scripts/status_check.py`, in `check()` where `flow-target` is reported today (line 191-194):

```python
    topic = index_topic(readme_lines)
    if flow_name == "autonomous" and target == "integration/all-features":
        report(readme, flow_line, "flow-target",
               "integration/all-features gathers every integration branch and is never a plan's target")
    elif flow_name == "autonomous" and topic and target and target != "integration/" + topic:
        report(readme, flow_line, "flow-target",
               f"a plan of index part targets integration/{topic}, found {target}")
```

### Docs (task F)

- `README.md`:
  - "Two flows" table, `autonomous` row, "Merged into": `integration/<name>`, gathered into `integration/all-features`.
  - "The integration branch": after its first paragraph a new subsection `### All features in one branch`: every run
    of autonomous flow also gathers every `integration/*` branch into `integration/all-features` (worktree
    `../<repo>.worktrees/integration-all-features`); you test that one branch and merge it into `main` yourself;
    a new integration branch starts from it, so a new list sees what is already there but not in `main`; the first
    autonomous run in a repository that already has integration branches gathers them too; a sync never stops a run:
    a conflict between two integration branches, or the branch checked out in your main checkout, is reported as
    `All features: …` and shown by `/wave-status`; rename a branch out of `integration/` to keep it out; link
    `[All-features branch](skills/wave-plan/layout-all-features.md#all-features-branch)`.
  - "In the morning": step 2 `git diff main...integration/all-features`; step 3 test in
    `../<repo>.worktrees/integration-all-features` (or check out `integration/all-features` in the main checkout
    while no run goes), then merge with `git merge --no-ff integration/all-features`; step 4 "merge that branch into
    `main` again" refers to `integration/all-features` after the next run gathered it; the closing line says
    `/wave-status` also shows the `integration/all-features` block.
  - Glossary: a row `| all-features branch | integration/all-features gathers every integration branch; you test it and merge it into main. |`.
  - Rules list, the claim bullet: also one sync at a time on `integration/all-features`.
- `examples/README.md`, the morning commands: `git diff main...integration/all-features` and
  `git merge --no-ff integration/all-features`, with one sentence that the run gathered `integration/wordstat-cli`
  into it.
- `skills/wave-plan/CHANGELOG.md`: append to the `- Unreleased — …` line one or two sentences: autonomous flow
  gathers every integration branch into `integration/all-features`, which the user tests and merges into `main`; new
  integration branches start from it; `wave-status` shows what is not gathered.

## Invariants and limits

- Nothing is committed on `integration/all-features` directly; it receives only `merge --no-ff` of `<main branch>` and
  of `integration/*` branches. No skill merges it into `<main branch>`, pushes it, or resolves a conflict in it.
- A sync never stops a run, never changes a README, wave file or status, and never touches `<main branch>`, the main
  checkout or another integration branch.
- The sync leaves `<af worktree>` clean: no tracked change and no `MERGE_HEAD` after any outcome.
- A refused sync claim writes nothing (as "Target claim", "Nothing written").
- Manual flow is unchanged: no skill creates the branch outside autonomous flow.
- Limit: an existing integration branch does not see later work of other indexes; it meets them only in
  `integration/all-features`. A conflict between two indexes is left to the user, who sees it in every run's report
  and in `/wave-status` until resolved. Merging a per-index branch alone into `main` carries the work that was in
  `integration/all-features` when that branch was created.

## Acceptance tests

Run in a scratch repository outside this one (task G, record `docs/rehearsals/all-features.md`), with the commands of
"All-features sync" as written in `skills/wave-plan/layout-all-features.md`:

1. **Migration.** `main` plus `integration/alpha` with one commit, no all-features branch. Sync → branch and worktree
   created; `git log -1 --format=%s integration/all-features` = `All features: bring in integration/alpha`;
   `git merge-base --is-ancestor integration/alpha integration/all-features` exits 0; the claim ref is gone; the line
   says `brought in integration/alpha`.
2. **New branch starts from it.** Create `integration/beta` as `autonomous.md` step 2 says (sync, then
   `git worktree add -b integration/beta … integration/all-features`) → alpha's change is in beta's worktree; the
   sync before it brought in nothing new.
3. **Idempotent.** A sync with nothing new → no new commit (head unchanged), line `brought in nothing new`.
4. **Conflict.** After 2, commit a change of the same line of the same file on alpha and, differently, on beta, then
   sync → sources run in name order, so alpha is brought in and beta conflicts: the line says
   `brought in integration/alpha · conflicts: integration/beta: <file>`; afterwards
   `git -C <af worktree> status --porcelain --untracked-files=no` prints nothing and
   `git -C <af worktree> rev-parse -q --verify MERGE_HEAD` fails. The next sync reports the same conflict again and
   brings in nothing new.
5. **Claim refused.** The claim ref exists with another holder line → line `not synced — claimed by <that line>`;
   `git for-each-ref` of `refs/heads` and `refs/wave-method` and `git worktree list` are unchanged.
6. **Checked out elsewhere.** Remove the all-features worktree and check the branch out in the main checkout → line
   `not synced — checked out at <main checkout path>`; the claim ref is released; nothing else changed.
7. **Status check.** `python skills/wave-plan/scripts/test_status_check.py` passes with new tests: a raw-list plan and
   an index-part plan with `target: integration/all-features` each give exactly one `flow-target` line; a raw-list plan
   with `target: integration/all-features-x` gives none.
8. **Layout.** `python skills/wave-plan/scripts/test_layout.py` passes (the new file is in the table, every reference
   names a section of the table, the README link names a heading).
