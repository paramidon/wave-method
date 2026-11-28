# The integration branch and autonomous planning

Part of the shared reference of the wave skills (`wave-plan/layout.md`, "Files of this reference").

## Integration target

In autonomous flow `<main>` is the integration branch and `<main checkout>` the integration worktree ("Names"). Every
merge that manual flow makes into `<main branch>` goes there instead; autonomous flow never changes `<main branch>` or
the main checkout.

- `wave-run`, and `wave-plan` in autonomous flow of planning, create the integration branch, in the integration
  worktree, when it is missing: from the head of `integration/all-features` after a sync ("All-features sync"), or from
  the head of `<main branch>` when `integration/all-features` does not exist. They merge `<main branch>` into it before
  a wave or before planning when `<main branch>` has commits it lacks
  (`wave-run/autonomous.md`, "Integration target"). Nothing else checks it out.
- It receives only `merge --no-ff`: approved feature branches, the tracking branches of its plans and `<main branch>`.
  Nothing is committed on it directly.
- **Plans of a target** are the plans whose own README, on their tracking branch, has a `Flow:` line naming
  `integration/<name>` — for each branch of `git branch --list "plan/*"`,
  `git grep -l -E "^- Flow: autonomous · target: integration/<name>( ·|$)" <branch> -- "plans/*README.md" ":!plans/archive"`.
  Use a result only if its README slug is that of the tracking branch; inherited READMEs are not authoritative.
  They write the same worktree, so their waves never run at the same time: while a wave of one of them is 🔄,
  `wave-run` and `wave-plan` of another stop `wave-running`.
  The atomic guard is the target claim ("Target claim"); this read of 🔄 marks stays as a second guard.
- The user reviews and merges `integration/all-features`, which gathers every integration branch
  ("All-features branch"), as one diff (`git diff <main branch>...integration/all-features`, then
  `git merge --no-ff integration/all-features` in the main checkout); one integration branch alone can be reviewed and
  merged the same way. No skill does either.
- Autonomous flow refuses to start a wave when it cannot guarantee this: stop `target-unsafe` before anything is
  written, when `target:` is not `integration/<name>`; the integration branch is checked out anywhere but the
  integration worktree; or the integration worktree is not on that branch, has tracked changes, or has an unfinished
  merge.

### Target claim

Every run that writes the integration worktree claims the target first and holds the claim until its last write: a
wave and the merge form of `wave-run` in autonomous flow, and `wave-plan` in autonomous flow of planning (a new plan or
a re-plan). The flow form of `wave-run`, a task-mode session (`… task <ID>`) and `wave-status` write nothing there and
take no claim. The claim of "All-features sync" works the same way, with its own ref
`refs/wave-method/claims/integration/all-features`.

- The claim is the ref `refs/wave-method/claims/integration/<name>`, which every worktree of the repository shares. It
  points to a blob whose one line names the holder, in ASCII only: `<plan> wave <N> <YYYY-MM-DD HH:MM> run <token>`,
  `<plan> wave <N> waiting <YYYY-MM-DD HH:MM> run <token>` (a wave waiting for task mode),
  `<plan> merge <YYYY-MM-DD HH:MM> run <token>` or `<plan> planning <YYYY-MM-DD HH:MM> run <token>`. Where another
  text names a holder line without ` run <token>`, the run appends it. `<token>` is eight random hex characters,
  chosen once per run, so no two runs hold the same oid:

  ```bash
  token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n')
  ```

  PowerShell: `$token = [guid]::NewGuid().ToString('N').Substring(0, 8)`.
- **Take** it by creating the ref with the zero object ID as its expected old value. Git creates the ref only when it
  does not exist, so of two runs that start together exactly one gets it:

  ```bash
  oid=$(printf '%s\n' "<holder line>" | git hash-object -w --stdin)
  git update-ref refs/wave-method/claims/integration/<name> "$oid" 0000000000000000000000000000000000000000
  ```

  PowerShell: `$oid = "<holder line>" | git hash-object -w --stdin`, then the same `git update-ref`. When
  `git rev-parse --show-object-format` prints `sha256`, the zero ID has 64 zeros. Keep the oid: every later step of
  the claim needs it. Print it (`echo "$oid"`; PowerShell `$oid`), keep it in the conversation and
  write it out literally in each later command (wait, takeover, release): shell variables do not survive from one
  command to the next, and a file is shared by every run on the machine, so a second run would overwrite it and the
  first could no longer release its claim. Never store the token or the oid in a file, not even in a temp folder. A lost oid is
  recomputed from the exact holder line by the take's first command without `-w`
  (`printf '%s\n' "<holder line>" | git hash-object --stdin`).
- **Refused** (the ref exists): read the holder with `git cat-file -p refs/wave-method/claims/integration/<name>` and
  stop `wave-running`, naming the holder line; nothing written. Only a resume takes over a held claim ("Take over"
  below).
- **Nothing written** by a refused claim, wait or takeover means: the attempt changed no ref, branch, worktree, commit
  or worktree file. `git hash-object -w` stores the holder blob before `git update-ref` tries the ref (git refuses a ref to a
  missing object), so each refused attempt may leave one unreachable loose blob in the object store; `git gc` prunes
  it later (after `gc.pruneExpire`, two weeks by default). Check that a stop wrote nothing by comparing refs and
  worktrees, not the object store.
- **Wait**: a wave that ends with `Waiting: task mode …` keeps the claim (it is still 🔄) and marks it as waiting,
  right after its "waiting for task mode" commit: store the line `<plan> wave <N> waiting <YYYY-MM-DD HH:MM> run
  <token>` with `git hash-object -w --stdin` as above, as `$wait`, then
  `git update-ref refs/wave-method/claims/integration/<name> "$wait" "$oid"`. Exit 0 → the claim now has the oid
  `$wait`. Otherwise the claim is no longer this run's: stop `wave-running`, naming the holder, instead of the
  waiting report.
- **Take over**: a `wave-run` that resumes a wave waiting for task mode (`wave-run/task-mode.md`) reads
  `cur=$(git rev-parse -q --verify refs/wave-method/claims/integration/<name>)` (PowerShell: `$cur = …`, the same
  command), then:
  - no ref: take the claim as above;
  - the holder line (`git cat-file -p "$cur"`) is the waiting line of this plan and wave: store this run's own line
    `<plan> wave <N> <YYYY-MM-DD HH:MM> run <token>` as `$oid`, then
    `git update-ref refs/wave-method/claims/integration/<name> "$oid" "$cur"`. Git moves the ref only while it still
    points to `$cur`, so of two resumes exactly one takes it over. Exit 0 → this run holds the claim with `$oid`;
    otherwise read the holder again and stop `wave-running`, naming it;
  - any other holder line, the running line of this same wave included (another resume runs it): stop
    `wave-running`, naming it.
- **Release** it right after the run's last write, and before the report of any stop after the claim:
  `git update-ref -d refs/wave-method/claims/integration/<name> "$oid"`. The expected old value, unique by its token,
  keeps a run from deleting a claim that is not its own. A run that did not get the claim releases nothing.
- A claim left by a session that is gone is released only by the user's decision ("Running waves"), with
  `git update-ref -d refs/wave-method/claims/integration/<name>` once no run holds it. `wave-status` shows every claim.

## Planning in autonomous flow

`wave-triage` and `wave-plan` run before a plan README exists, so they take their **flow of planning** from, in this
order:

1. the arguments: `flow autonomous` or `flow manual` as their first two words, for example
   `/wave-plan flow autonomous plans/<date>-<topic>/index.md part <K>` ·
   `$wave-plan flow autonomous plans/<date>-<topic>/index.md part <K>`, or
   `/wave-triage flow autonomous <list>` · `$wave-triage flow autonomous <list>`;
2. for `wave-plan` of an index part: the index header line `- Flow: autonomous · target: integration/<topic>`, which
   `wave-triage` writes when its flow of planning is autonomous;
3. otherwise manual: both skills behave exactly as if this subsection did not exist.

A re-plan's flow is its README `Flow:` line; a `flow` argument that differs from it stops `flow-mismatch` (the flow
form of `wave-run` changes the line).
A re-plan in autonomous flow takes the target claim ("Target claim"), holder line
`<plan> planning <YYYY-MM-DD HH:MM>`, after its lock check and before it writes anything, and releases it after its
merge into the integration worktree; refused → stop `wave-running`, nothing written.

In autonomous flow of planning:

- `wave-plan` writes `- Flow: autonomous · target: integration/<name>` into the README, where `<name>` is the index
  `<topic>` for an index part and the plan slug for a raw list.
- Neither skill asks the user a question. Each point where it would ask has the answer of the table below. A
  situation the table does not cover stops with the closest code; its `next:` says what the user must decide.
- A stop is the first line of the answer after `Started:`: `Stop <code>: <one line> — next: <command or action>`.

| Point | Where | Manual flow | Autonomous flow |
|---|---|---|---|
| a problem can be read two ways that lead to different work | `wave-triage` step 3; `wave-plan` step 1, also for an index's "Open questions" | ask all such questions once | "Assumed readings"; no question |
| one problem alone exceeds the part budget | `wave-triage` step 5 | tell the user and ask | the problem goes into no part; "Open questions" gets `P<n>: needs a research step first (not planned, autonomous flow)`; the other parts are written |
| the tracking branch or folder of a new plan already exists | `wave-plan` step 9; autonomous flow: check 0 of "Chained parts and the integration branch", before anything is written | ask the user | stop `plan-exists`; nothing written |
| a re-plan's `flow` argument differs from its README `Flow:` line | `wave-plan` re-planning | — | stop `flow-mismatch`; nothing written |
| a feature is re-planned a second time | `wave-plan` re-planning ("Re-plan escalation") | escalate it | escalate it and add it to `manual review:` |
| a feature would be re-planned a third time | `wave-plan` re-planning ("Re-plan escalation") | hold it; stop `replan-limit` when only held features have open entries | the same; nothing overrides the limit but the user's command |

### Assumed readings

Of two or more readings, take the first rule that decides:

1. the reading closer to the user's own words (the verbatim list and the clarifications already given);
2. the reading that changes less existing behaviour (it adds rather than replaces, and leaves defaults as they are);
3. the reading with less work.

Record every choice in the Assumptions list of the file being written: the index (with the problem) or the README
(with the feature built on it):

```
- Assumed (autonomous, not asked) · P3: <the question> → <the chosen reading>; not chosen: <the other reading>
```

`wave-plan` copies the assumed lines of its part's problems from the index into the README, with the feature ID in
place of the P. `wave-run` copies a feature's assumed lines into "Worth a look" of its review brief
(`wave-run/SKILL.md` step 7), so the user meets them in the review block.

### Chained parts and the integration branch

In autonomous flow `wave-plan` uses `<main>` = the integration branch and `<main checkout>` = the integration worktree
("Names"). All plans of an index share `integration/<topic>`, so a later part is planned and run against the code of
the earlier parts before the user has merged them. In order, before step 1 of `wave-plan`; a stop in checks 0 to 3
leaves no branch, worktree, commit or claim behind:

0. A new plan of an index part, whose slug the index "Parts" table fixes: stop `plan-exists`, nothing written, when
   the branch `plan/<slug>` exists, the folder `../<repo-folder>.worktrees/<slug>-plan` exists, or the plan folder
   exists on `<main branch>` or, when that branch exists, on `integration/<topic>`
   (`git cat-file -e <branch>:<plan folder>/README.md`). A raw list chooses its slug so that none of these exists, and
   never stops here.
1. Take the target claim ("Target claim"), holder line `<slug> planning <YYYY-MM-DD HH:MM>`; refused → stop
   `wave-running`, naming the holder. Then stop `wave-running`, naming the plan and wave, when a plan with the same
   target has a 🔄 wave ("Integration target"). Every stop from here on releases the claim first.
2. The checks of `wave-run/autonomous.md`, "Integration target", step 1, without its claim (stop `target-unsafe`).
3. The part is marked "plan after part J is merged": read part J's README,
   `git show <source>:plans/<date>-<topic>/plan-<J>/README.md`, from the first source that has it: part J's tracking
   branch `plan/<slug of part J>` (the slug in the index "Parts" table); else `<main branch>` (a part J run in manual
   flow loses its tracking branch at its last merge); else `integration/<topic>`, when that branch exists. Part J is
   merged when every feature of that README is `✅ merged` or ➖ and each of their `Merged` hashes is in
   `integration/<topic>` (only when that branch exists) or in `<main branch>`
   (`git merge-base --is-ancestor <hash> <branch>`). Otherwise stop:

   ```
   Stop part-unmerged: part <J> — F<k> <status> (<Waiting for>), … — next: …
   ```

   `next:` names, per feature, what it waits for: a `👀 review` feature its review and its merge command, a ⚠️ or 🔄
   feature its `Waiting for`. Give each command in both forms ("Commands"). When no source has the README:
   `part <J> is not planned`, with its `/wave-plan` command. Whoever drives an unattended run moves on and reports
   the waiting part with that line.
4. `wave-run/autonomous.md`, "Integration target", step 2 (create the branch and worktree, bring in `<main branch>`;
   stop `target-conflict`): the first write to the integration worktree.

Then `wave-plan` reads the code and runs the tests in the integration worktree, creates the tracking branch from the
integration branch, merges it into the integration worktree, never into the main checkout, and releases the claim
right after that merge (`wave-plan` step 9). The plan folder is on the integration branch only, until the user merges
it into `<main branch>`.
