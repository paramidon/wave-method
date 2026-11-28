# wave-run — the final report

Read by the `wave-run` coordinator right before it prints a final report: at the end of a wave (`SKILL.md` step 9),
at a stop, at a task-mode wait, and at the end of the merge form (`wave-run/merge.md`). Read it again before every
final report, also when it was read earlier in the session: the report is written long after step 1, and this file
is its only source.

## The format is part of the user's request

The user asked for this report by running the command, and its format is part of that request. Print it as the
template below shows.

- Every section marked "always" is printed in every report, in this order, even when it has one row, repeats what
  an earlier message said, or everything in it is green. Commentary is collapsed when the answer arrives, so the
  report is the user's whole view of the plan.
- Tables stay tables and lists stay lists. Never retell a section in a paragraph and never merge two sections.
- A review block is printed in full. A link to `reviews/<feature>.md` may follow it and never replaces it.
- Headings, column names and plain words are in the user's language. Statuses (the emoji), IDs, branch names,
  paths, commands and the date-time format are written exactly as the plan and the template write them.
- The environment's default answer style (short prose, no tables, no repeated facts) does not shorten this report.
  A section marked "when …" is printed only when its condition holds.

## Wave report

Used after step 8 of a wave: a finished wave, a stopped wave and a wave waiting for task mode.

````
Stop <code>: <one line> — next: <command or action>

## Wave <N> · <plan> — <wave status from README "Waves">

- Flow: <flow value>
- <All features: line of each sync of this run, autonomous flow only>

### Waves

| Wave | Status | Tasks |
|---|---|---|
| 1 | ✅ | A, B |
| … | … | … |

### Tasks of wave <N>

| Task | Status | Done | Feature |
|---|---|---|---|
| E | ✅ | <the task's Done:, one line> | F1 |

### Features

| Feature | Status | Tasks | Waiting for | Branch |
|---|---|---|---|---|
| F1 <title> | 👀 review | 7/7 | review | `feat/<plan>/<feature>` |

### Merges and checks

- Task merges: <each conflict and how it was resolved, or "no conflicts">
- Check: `<command>` in `<feature worktree>` → <result>; <known failures that did not count, if any>

### Problems

- New: **I<n>** <essence> (<task, feature>; F<k> re-planned <c>× → next re-plan <escalated · held>)
- Closed: **I<n>** → <closing status>; changed statuses: <item: old → new>

### Auto-merged

<merged block of every feature merged in this run ("Feature review"), each followed by a blank line>
- **F<m> <title>** not merged: <manual review · ⚠️ I<n>: <the condition that failed> · `main-dirty`: <reason>>

### Check by hand

- F<k> in `<feature worktree>`: <action> → <what one should see>

### Ready for review

<review block of every `👀 review` feature>

### Next

<next command, both forms>

Merge F<k> "<title>" — <what it changes, one line> (feat/<plan>/<feature>) into <main>? Answer: merge F<k> · later · problems F<k>: <what is wrong>

Started: <YYYY-MM-DD HH:MM> · Finished: <YYYY-MM-DD HH:MM> (<duration>)
````

| Section | When | Content |
|---|---|---|
| Stop line | the wave stopped | `SKILL.md`, "Stops"; it is the first line of the report; for `git-read-only` in Codex the permission block of `layout.md`, "Vendors", "Permissions in Codex", follows it |
| Title | always | the wave's status as README "Waves" now has it: ✅, ⚠️ with its entry IDs, ❌, or `🔄 waiting for task mode` |
| Flow | always | the flow as the run read it, in the README syntax of `layout.md`, "Flow": `- Flow: manual` (also when absent), or `- Flow: autonomous · target: integration/<name> · manual review: <F-IDs>` (use the resolved target and omit the last part when the list is empty) |
| All features | autonomous flow, a sync ran | each `All features:` line of this run's syncs (`layout.md`, "All-features sync"), verbatim, one list item each, in the order they ran |
| Waves | always | one row per wave of the plan, from README "Waves"; `Tasks` lists the wave's task IDs |
| Tasks of wave N | always | one row per task of this wave; `Done` is the task's `Done:` line in one line, or the reason it is ⚠️, ❌ or waiting |
| Features | always | one row per feature of the plan, from README "Features"; `Tasks` is `<done>/<total>` followed by the IDs of the tasks still missing; `Branch` is `feat/<plan>/<feature>`, for a `👀 review` feature the branch to review |
| Merges and checks | always | task merges with their conflicts, then the check result of every feature worktree touched (what passed, what failed) |
| Problems | always | new entries of `problems.md` (the essence of each), entries this wave closed and the statuses that changed; `none` when there is nothing; a feature re-planned at least once (`layout.md`, "Re-plan escalation") adds its count and what the next re-plan does to each new entry's line, which otherwise ends after `<task, feature>` |
| Auto-merged | autonomous flow | for every `👀 review` feature that "Auto-approval" of `wave-run/autonomous.md` looked at in this run: merged → its merged block of `layout.md`, "Feature review", in full (its `Approved:` line says why and the review block rules for "How to test" apply); not merged → one line (manual review, the failed condition with its entry, or `main-dirty` with the reason); `none` when no feature was `👀 review` |
| Check by hand | a feature that is not `👀 review` has something tests do not cover (UI, visuals) | one line per check, in its feature worktree |
| Ready for review | a feature is `👀 review` | the review block of `layout.md`, "Feature review", for every `👀 review` feature (this wave's and earlier ones), from its `reviews/<feature>.md`, without the `Merge:` line (autonomous flow: with it, since no question is asked); nothing else about a ready feature (no task list, check result, test counts, commits or diff statistics). When two ready features change the same paths (`git diff --name-only <main>...<branch>` of each), add one line naming the paths: the second merge brings the first one in from `<main>` and may need conflict resolution. |
| Next | always | the next command from the table below, for a fresh session, in both forms (`layout.md`, "Commands") |
| Merge question | a feature is `👀 review`, manual flow only | one line per `👀 review` feature, as in the template (`SKILL.md` step 10) |
| Times | always | the last line (`layout.md`, "Run times") |

**The next command:**

| Situation | Next command |
|---|---|
| a feature is `👀 review` | review it, then `/wave-run <plan folder> merge <F-ID>`<br>`$wave-run <plan folder> merge <F-ID>` (for `main-dirty`, clear the reason first) |
| a later wave is ⬜ | `/wave-run <plan folder> <N+1>`<br>`$wave-run <plan folder> <N+1>`; it waits for a review only if its `Depends on:` names the feature |
| waiting for task mode | one per task, in launch-group order: `/wave-run <plan folder> <N> task <ID>`<br>`$wave-run <plan folder> <N> task <ID>` — fresh session, model: `<models of the task's tier>` (`<tier>`), needs `<tool>`; a weaker model stops `tier-mismatch` |
| open problems | `/wave-plan <plan folder>`<br>`$wave-plan <plan folder>`, listing them; a feature held at the re-plan limit: decide, then `/wave-plan <plan folder> override F<k>: <direction>`<br>`$wave-plan <plan folder> override F<k>: <direction>` |
| last wave done, plan from an index | the index parts plannable now: `/wave-plan <index> part <K>`<br>`$wave-plan <index> part <K>` |
| autonomous flow, `integration/<name>` has commits `<main branch>` lacks | when `git merge-base --is-ancestor integration/<name> integration/all-features` succeeds: review `git diff <main branch>...integration/all-features`, then merge it yourself in the main checkout: `git merge --no-ff integration/all-features`; otherwise review `git diff <main branch>...integration/<name>`, then merge it yourself in the main checkout: `git merge --no-ff integration/<name>` (not in integration/all-features: see the All features line) |

## Stop before the wave started

Nothing was changed except, for `plan-defect`, the problem entry and, in autonomous flow, what a sync of this run
gathered into `integration/all-features`. The report is the stop line (for `git-read-only` in Codex followed by the
permission block), the `Flow:` line, the `All features:` lines when a sync ran (autonomous flow), verbatim, one list
item each, as the "All features" section of the wave report, one or two lines on what was found (the wave, feature or
file it concerns), the "Waves" and "Features" tables of the wave report, and the times line.

## Merge report

Used at the end of the merge form (`wave-run/merge.md`).

````
## Merge · <plan>

- Flow: <flow value>
- <All features: line of each sync of this run, autonomous flow only>

### Features

| Feature | Status | Tasks | Waiting for | Branch |
|---|---|---|---|---|

### Merged

- **F<k> <title>** → `<main>` `<hash>`: <"Essence" of its brief>

### Not merged

- **F<k>**: <later (`review`) · `main-dirty`: <reason> · rejected → I<n>, I<m>>

### Checks

- `<command>` in `<feature worktree>` after merging `<main>` in → <result>; conflicts: <how resolved, or "none">

### Next

<next command, both forms, or "finished; archived">

Started: <YYYY-MM-DD HH:MM> · Finished: <YYYY-MM-DD HH:MM> (<duration>)
````

"Features" is always printed with every feature of the plan as README "Features" has it after "Record". "Merged",
"Not merged" and "Checks" are printed when they have a line. "Next" follows the table of the wave report, or says
`finished; archived` when the plan was archived. The merge form with no wave ⬜ or ❌ first shows the "Ready for
review" section and the merge questions of the wave report (`wave-run/merge.md`, "Entry points"). In autonomous
flow use its "Auto-merged" section for auto-approval and show the merge command for features still ready for review.
The `Flow:` line is always printed.
The `All features:` lines are printed in autonomous flow.
Autonomous flow: each "Merged" line is the feature's merged block instead (`layout.md`, "Feature review").

## Flow report

Used at the end of the flow form (`wave-run/autonomous.md`, "Flow form").

```
## Flow · <plan> — <manual|autonomous>

- Flow: <new flow value>

### Features

| Feature | Status | Tasks | Waiting for | Branch |
|---|---|---|---|---|

### Next

<next command, both forms>

Started: <YYYY-MM-DD HH:MM> · Finished: <YYYY-MM-DD HH:MM> (<duration>)
```

A stop of the flow form (`wave-running`, `target-unsafe`, `target-unmerged`) is reported as "Stop before the wave
started".

## Before sending

Compare the report with the template: every "always" section is there, in order, as a table or list. If one is
missing or retold as prose, rewrite the report before sending it. In autonomous flow every merged feature is a
full merged block, never a one-line summary.
