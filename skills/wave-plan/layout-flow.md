# Review, flows and approval

Part of the shared reference of the wave skills (`wave-plan/layout.md`, "Files of this reference").

## Main readiness

`<main checkout>` is ready for a merge of branch `B` when all of these hold:

1. it is on `<main>` (`git -C <main checkout> branch --show-current`);
2. its index has no staged changes (`git -C <main checkout> diff --cached --quiet`) — git refuses a merge
   otherwise;
3. no unstaged tracked change touches a path the merge changes: the paths of
   `git -C <main checkout> diff --name-only` and of `git diff --name-only <main>...B` do not intersect.

Untracked files never matter. Not ready → `main-dirty`, with the reason (`not on <main>`, `staged changes`, or
the overlapping paths). Never stage, unstage, stash, reset or check out anything in `<main checkout>` to make it
ready.

## Feature review

A feature branch `feat/<plan>/<feature>` holds only its own feature: its tasks run on it or on task branches merged
back into it, every other feature has its own branch, and `<main>` (merged in before each wave and before review)
brings in only merged features. So the feature branch is the branch the user reviews; each ready feature is offered
on its own and can be merged alone, in any order. Its brief `reviews/<feature>.md` on the tracking branch
(`wave-run/SKILL.md` steps 7 and 8) keeps the record: the essence, how to test it, what each task did, the check
result. The user sees only the short **review block** below — in the `wave-run` report, in `wave-status` and in
the `merge` form — so they can review the feature without reading the plan.

Review block, in the user's language and plain words, at most about ten lines:

```
**F1 · <title>** · `feat/<plan>/<feature>` · `<feature worktree path>`
<Essence: what changes for the user once it is merged, before → after, one or two sentences.>
How to test:
1. <an action specific to this feature> → <what the user should see>
2. …
Worth a look: <only when there is something the user may not expect; otherwise no such line>
Merge: `/wave-run <plan folder> merge F1` · `$wave-run <plan folder> merge F1`
```

- "How to test" holds only the steps specific to this feature, at most five, each with its expected result. Never
  how to build, start or test the project, `cd`, the test suite or its counts: the user knows their project. A
  feature with nothing to see by hand (a refactoring, CI, a library change) gets one step: the command that shows
  it works and what its output proves. Nothing recorded → `How to test: not recorded — <Done when>`.
- Not in the block: the task list, the check result, test counts, commits, diff statistics, where the text came
  from. They stay in the brief and the git history.
- `wave-run` leaves out the `Merge:` line: its step 10 asks instead. `main-dirty` adds one line with the reason.

A feature merged into an integration branch (autonomous flow, "Flow") is shown with its **merged block**: the review
block with two lines changed, built from the same brief, so the user can test it in the integration worktree, where
it sits together with the other features merged since the user's last merge:

```
**F1 · <title>** · merged into `integration/<name>` `<hash>` · `<integration worktree path>`
<Essence>
How to test:
1. <an action specific to this feature> → <what the user should see>
Worth a look: <as in the review block>
Approved: <auto — every task ✅ or ➖, check green, no open entry, tier gate clean, scope clean, not under manual review · by the user>
```

The brief stays on the tracking branch after the merge, in every flow; nothing deletes it, and archiving moves it
with the plan.

The user reviews the code with `git log --oneline --no-merges <main>..<branch>` and `git diff <main>...<branch>`
when they want to; skills do not print these commands in the block.

- **Approval** is one of: an answer in the `wave-run` session that names the feature (`merge F1`); the command
  `/wave-run <plan folder> merge <F-IDs>` · `$wave-run <plan folder> merge <F-IDs>`; the user's own `git merge` of
  the branch into `<main>` (a merge commit or a fast-forward; a squash merge is not detected). Silence, `later`
  or a general "ok" for several features is not an approval. In autonomous flow the auto-approval of `wave-run`
  ("Flow", "Auto-approval") is the approval too; it merges into the integration branch only. In manual flow no
  skill merges a feature on its own.
- **Merge hash** of a branch the user merged: the last line of
  `git log --merges --ancestry-path --format=%h <branch>..<main>`; none → the branch head (a fast-forward).
- **Rejection**: the user's findings become open entries `[I<n> · review / feature F<k>]`, and the feature becomes
  ⚠️ blocked; a re-plan adds fix tasks to the same feature.

## Flow

A plan runs in one of two flows. The flow decides only who approves a `👀 review` feature and where an approved
feature is merged. Merge mechanics (`wave-run/merge.md`), the tier gate, never pushing, never committing directly on
`<main branch>` and never merging a feature partially are the same in both.

| Flow | Who approves a `👀 review` feature | Merged into | Questions to the user |
|---|---|---|---|
| `manual` (default) | the user ("Feature review") | `<main branch>` | at the points of the decision table |
| `autonomous` | `wave-run` when "Auto-approval" holds; the user for a feature under manual review | the integration branch ("Integration target"), gathered into `integration/all-features` ("All-features branch") | none |

The flow is a header field of the plan README:

```
- Flow: autonomous · target: integration/<name> · manual review: F2, F5
```

- A README without a `Flow:` line, or with `- Flow: manual`, is in manual flow and behaves exactly as if this section
  did not exist.
- `target:` names the integration branch; without it the target is `integration/<name>`, `<name>` as "Names" defines
  it. A plan of an index part in autonomous flow names `integration/<topic>`, whether it was planned in autonomous
  flow or switched later by the flow form: all parts of an index share one integration branch ("Planning in
  autonomous flow"). The status check reports `flow-target` for an index part with another `target:`.
- `manual review: <F-IDs>` is optional: these features are never auto-approved. Each stays `👀 review` with
  `Waiting for: review` until the user approves it ("Feature review"), and every wave whose `Depends on:` names it
  stops `feature-unmerged` until then.
- `wave-plan` writes the line only when its flow of planning is autonomous ("Planning in autonomous flow").
  Afterwards it is changed only by the flow form `/wave-run <plan folder> flow <manual|autonomous> [review <F-IDs>]` ·
  `$wave-run <plan folder> flow <manual|autonomous> [review <F-IDs>]` (`wave-run/autonomous.md`, "Flow form") and by
  an escalated re-plan, which adds a feature to `manual review:` ("Re-plan escalation"); both only while no wave of
  the plan is 🔄: a flow never changes inside a running wave.
- `wave-run` reads the flow from the README on the tracking branch in its step 1 and keeps it for the whole run,
  including the resume of a task-mode wait. `wave-plan` and `wave-triage` follow their flow of planning instead
  ("Planning in autonomous flow").
- Switching to manual is refused while the integration branch has commits `<main branch>` does not have (stop
  `target-unmerged`): the user merges it first, so every feature branch again differs from `<main branch>` only by
  its own feature.

### Auto-approval

In autonomous flow `wave-run` approves a `👀 review` feature itself only when all of these hold. It checks them right
before the merge (`wave-run/autonomous.md`, "Auto-approval"):

1. every task of the feature, in every wave, is ✅ or ➖;
2. its full check is green after `<main>` was merged into its branch, and that merge changed none of the feature's own
   lines (`wave-run/merge.md`, "Merge one feature", step 1);
3. no open entry of `problems.md` concerns the feature or one of its tasks;
4. the tier gate is clean: every commit of the feature branch whose subject names one of its tasks
   (`<plan> <feature-id> / <task-id>: …`) has a `Wave-Model` trailer naming a model of that task's tier or higher
   ("Tier gate");
5. the feature is not listed under `manual review:`.
6. its scope is clean: every path that a non-merge commit of `<main>..feat/<plan>/<feature>` touched
   (`git log --no-merges --name-only --format=`) is in scope for one of the feature's tasks as `wave-run/SKILL.md`
   step 5, "Scope", defines it.

| Condition that fails | The feature |
|---|---|
| 5 | stays `👀 review`, `Waiting for: review`, until the user approves it |
| 1, 2, 3, 4 or 6 | becomes ⚠️ blocked, `Waiting for: I<n>`, naming its open entry (a new entry for 2, 4 and 6) |
| `<main checkout>` is not ready ("Main readiness") | stays `👀 review`, `Waiting for: main-dirty` |

The run goes on with everything that does not depend on a feature left unmerged.

### Results of an autonomous run

What the user is shown after an unattended run, by every reader (the `wave-run` report, `wave-status`, the
`wave-auto` final report): per plan in autonomous flow, from its README and briefs on the tracking branch:

| Feature | Shown as |
|---|---|
| `✅ merged`, and its `Merged` hash is not in `<main branch>` yet (`git merge-base --is-ancestor <hash> <main branch>` fails) | its merged block ("Feature review") |
| `👀 review` | its review block, with the `Merge:` line |
| ⚠️ blocked | one line: `F<k> <title> — ⚠️ I<n>: <essence of the entry>` |
| 🔄 or ⬜ | one line: `F<k> <title> — <status>, waiting for <Waiting for>` |

Merged features drop out of this view once the user has merged the integration branch into `<main branch>`. A feature
without a brief (a plan run by an older `wave-run`) is shown as `wave-status` builds a missing brief.

### Decision table

Every point where `wave-run` asks the user or waits for them. Manual flow is the behaviour of `wave-run/SKILL.md` and
`wave-run/merge.md`; autonomous flow follows `wave-run/autonomous.md`. To **skip** a task (`wave-run/autonomous.md`,
"Skipped tasks") is to not launch it and mark it ⚠️ with the entry that blocks it.

| Point | Where | Manual flow | Autonomous flow |
|---|---|---|---|
| a feature is `👀 review` | step 10; merge form without a wave | ask per feature; merge only what the user approves | "Auto-approval"; no question |
| open entries concern this wave | step 1 | show them and ask whether to proceed; no → stop `open-problems` | proceed; skip the tasks of a feature that has an entry with `status: open` |
| task branches of this wave exist | step 1 | ask: continue from them, delete them, or stop `leftover-branches` | never reuse or delete them: stop `leftover-branches` |
| `Depends on: F<k> merged` and F<k> is not `✅ merged` | step 1 | stop `feature-unmerged` | the same stop; "Auto-approval" has usually merged F<k> before |
| a feature check is red before the wave | step 3 | stop `red-before-wave` | new entry; the feature is ⚠️ blocked; skip its tasks; the wave goes on |
| an out-of-scope edit, or unusable direct work | step 5 | entry; ask the user; never cleaned up by a new commit | entry; do not merge the task (a direct task is reverted, never cleaned up by a new commit); the task is ⚠️ and the feature ⚠️ blocked; skip its dependants |
| a merge conflict would change a plan solution | step 6 | stop `design-conflict` | abort the merge; entry; the task is ⚠️ and the feature ⚠️ blocked; skip its dependants; the wave goes on |
| a task stays red after 2 attempts | fix loop | the task is ⚠️; stop `red-after-merge` if no other task can continue | the same |
| no model of a task's tier; a session or work below its tier | steps 1 and 5, task mode | stop `tier-missing` or `tier-mismatch`; the work runs again on its tier | the same; never waived |
| a task needs task mode | step 4 | `Waiting: task mode` with one command per task | the same; whoever drives the run starts those sessions |
| merging `<main>` into a ready feature changed its own lines | `merge.md` step 1 | show the resolution and ask again | not merged: entry, the feature ⚠️ blocked |
| `<main checkout>` is not ready for a merge | `merge.md` step 2 | ask the user to clear it; `main-dirty` if left for later | `main-dirty`; no question |
| every feature is merged | step 8; `merge.md` "Record" | archive the plan ("Archive") | no archive: the tracking branch stays until the user merged the integration branch |
