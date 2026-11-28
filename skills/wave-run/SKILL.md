---
name: wave-run
description: Third stage of the wave-triage → wave-plan → wave-run pipeline. Execute one wave of a plan folder written by wave-plan — run the tasks as subagents (in parallel where the environment allows; a task worktree only for concurrent tasks of one feature), merge each task branch into its feature branch, resolve conflicts, run the tests, record task, wave and feature status plus found problems on the plan's tracking branch, keep earlier statuses current when problems close, offer each feature whose tasks (possibly spread over several waves) are all done for the user's review on its own branch, merge it into the main branch only when the user approves that feature (in the same session, or later with "/wave-run <plan> merge <F-ID>"), or, in a plan whose flow is autonomous, approve it itself under fixed conditions and merge it into an integration branch the user merges later, and archive the plan when it is finished. Uses a run lock and stop codes. Waves of different plans may run at the same time. Use when the user says "/wave-run <plan> <N>", "запусти волну N", "/wave-run <plan> merge F1", "смержи фичу", or asks to run the next wave of a plan in plans/ or to merge a reviewed feature. Recommended model: medium complexity (Sonnet 5.5 / GPT-6.2-Sol) — the coordinator only dispatches, merges, checks and records; but a wave with high tasks needs access to a high-complexity model for its tasks.
---

# wave-run — execute one wave of a plan

Language: talk to the user in the language of their messages; write everything into the repository in English,
always (`wave-plan/layout.md`, "Language"). Start and end time of the run: `wave-plan/layout.md`, "Run times".

Skill paths such as `wave-plan/layout.md` are relative to the wave skills folder, the parent of this skill's
folder (`wave-plan/layout.md`, "Skill paths").

**A task-mode session** (arguments `… task <ID>`): read `wave-run/task-mode.md` next, before any other file, whole and
in a tool call of its own that prints that file and nothing else (read together with long files, its middle can be
cut). Its "Commit rules" cover every commit of such a session, which gets no launch header (step 4).

## Layout

Read `wave-plan/layout.md` first, then the `layout-*.md` files beside it that its "Who reads what" lists for your
role: each whole, in a tool call of its own that prints that file and nothing else, never by a search or a line range
(a long output is cut in the middle). Together they are the single source of truth for the plan folder layout, **what
the coordinator reads**, model tiers, branch and worktree names, status rules, "Running waves", the problem-log format
and the Markdown rules, "Main readiness", "Feature review" and "Archive"; this skill does not repeat them.

Arguments: the plan folder and the wave number. Without a number, take the first wave with status ⬜ or ❌; if
there is none but a feature is `👀 review`, offer the ready features for review (see `wave-run/merge.md`).
Without a folder, take the most recent plan folder in `plans/` (not under `archive/`) that has unfinished waves
or a `👀 review` feature, and name it to the user. Task-mode forms:
`/wave-run <plan folder> <N> task <ID>` · `$wave-run <plan folder> <N> task <ID>`. Merge form (the user approves
the named features after review): `/wave-run <plan folder> merge <F-IDs>` · `$wave-run <plan folder> merge <F-IDs>`
(see `wave-run/merge.md`).
Flow form (switches the plan's flow between waves, `layout.md`, "Flow"):
`/wave-run <plan folder> flow <manual|autonomous> [review <F-IDs>]` ·
`$wave-run <plan folder> flow <manual|autonomous> [review <F-IDs>]` (see `wave-run/autonomous.md`, "Flow form").
**Coordinated run** (`layout.md`, "Coordinated runs"; steps `wave`, `task`, `flow`): the plan must be in
autonomous flow, else stop `manual-flow` before anything is written. Every task runs in task mode
(`task-mode.md`): no task subagent is launched and `tier-missing` is not checked, because the coordinator
launches each task on a model of its tier. Nothing is asked, `report.md` is not read, and the run ends with the
return line of that section instead of the final report. Step 1 writes `Capabilities: coordinated run (every task
in task mode)`.

The coordinator does not write task code itself (except merge-conflict resolution) and does not change the
plan's solutions.

## Model of work

- A **feature** is one deliverable; its tasks may span waves. A **wave** only schedules tasks that can run together.
- Tasks run on the **feature branch** (direct) or on task branches merged back into it (step 4). A feature branch
  holds only its own feature, so it is the branch the user reviews (`layout.md`, "Feature review").
- A feature whose tasks are all ✅ or ➖ and whose full check is green becomes `👀 review` and waits for the user's
  review. It reaches `<main>` only when the user approves that feature (step 10, `wave-run/merge.md`), or, in
  autonomous flow, when `wave-run` auto-approves it (`layout.md`, "Flow").
- Statuses and problem entries live on the **tracking branch** `plan/<plan>`; task and feature branches never edit
  `plans/`. The tracking branch is merged into `<main>` once per run that merges a feature.

## Hard rules

- **Nothing is ever committed directly on the main branch** (`master`/`main`). It only receives
  `merge --no-ff` of an approved feature branch and of the tracking branch (`wave-run/merge.md`). In autonomous
  flow it receives nothing: `<main>` is the integration branch (`layout.md`, "Integration target").
- **The coordinator never works in the main checkout.** All edits, git commands and builds run in the
  worktrees below (use `git -C <path>` or set the working folder there). The main checkout is touched only
  for reading and for the final merges.
- **A feature is never merged into the main branch partially**: not while any of its tasks is ⬜, 🔄, ⚠️ or ❌.
- **A feature is never merged without the user's approval** of that feature (`layout.md`, "Feature review"), or,
  in autonomous flow, by the auto-approval of `wave-run/autonomous.md`, which merges into the integration branch
  only. In manual flow a wave only makes it `👀 review`; there is no "merge all" default.
- **A task is never run on a model below its tier** (see "Environment capabilities"), and work done below its
  tier is never merged (`layout.md`, "Tier gate"; step 5).
- **Every final report follows the template of `wave-run/report.md`**, read right before writing it. The
  environment's default answer style never shortens it. A coordinated run returns its return line instead
  (`layout.md`, "Coordinated runs").
- Never push.

## Environment capabilities

Tiers: `layout.md`, "Model tiers" (a README `Models:` line may name concrete models of the same tier or higher).
The coordinator is always `medium`.
In step 1 determine the capabilities of `layout.md`, "Environment capabilities", and write them into the wave
file's Execution (`Capabilities: …`).

| Capability | Used for | If missing |
|---|---|---|
| subagents | every task | every task runs in task mode |
| parallel subagents | one launch group at once, up to the parallel limit (`layout.md`, "Environment capabilities") | launch the group's tasks one after another; same worktrees and checks |
| model choice per subagent | tiers; the model of a tier per vendor: `layout.md`, "Vendors" | a task whose tier is at most the default subagent model's tier runs as usual; a higher task runs in task mode on a model of its tier; no such model in the environment → stop `tier-missing` |
| continuing a subagent | commit requests, fixes, conflicts | a new subagent of the same tier gets the original prompt, the previous report, the diff of its work and the error text; it counts as an attempt |
| a tool from the task's `Needs` | that task | the task runs in task mode, in a session that has the tool |
| built-in worktree isolation | optional | `git worktree add` as in step 4 (the default) |

A task that cannot run as a subagent runs in **task mode** (one task in one fresh session):
`wave-run/task-mode.md`.

## Names

`<main>`, `<plan>`, `<plan folder>`, `<feature>`, `<task>` and the branch and worktree of each: `layout.md`,
"Names". Every name carries the plan, the feature and the task, so branches of different plans, features and
waves never look alike.

## Stops

Every stop prints `Stop <code>: <one line> — next: <command or action>` as the first line of the report
(`wave-run/report.md`).
A stop after the wave started is also the last line of the wave file's "Execution" and is committed with
`Plan <plan>: wave <N> stopped`. A stop before the wave started writes nothing, except `plan-defect`: its entry is
appended to `problems.md` on the tracking branch (tracking worktree as in step 2) and committed as
`Plan <plan>: plan defect I<n>`; the wave stays ⬜. In autonomous flow a sync of `autonomous.md`, "Integration
target", step 2 may have gathered work into `integration/all-features` before such a stop; it stays.
For `git-read-only` in Codex the permission block of `layout.md`, "Vendors", "Permissions in Codex", follows the stop
line. A stop whose own record cannot be written is only reported.

| Code | When | Next |
|---|---|---|
| `wave-running` | a wave of this plan is 🔄, unless it is this wave waiting for task mode; in autonomous flow also a target claim held by another run (`layout.md`, "Target claim") | wait for it, or the user releases the lock |
| `earlier-wave-open` | an earlier wave is ⬜, 🔄 or ❌ | run or re-plan that wave |
| `feature-unmerged` | the wave file's `Depends on:` names `F<k> merged` and F<k> is not `✅ merged` | review F<k> (`layout.md`, "Feature review"), then `/wave-run <plan folder> merge F<k>`<br>`$wave-run <plan folder> merge F<k>` |
| `leftover-branches` | task branches or worktrees of this wave exist | the user: continue from them, delete them, or stop |
| `open-problems` | open entries concern this wave and the user said stop | `/wave-plan <plan folder>`<br>`$wave-plan <plan folder>` |
| `plan-defect` | the wave file lacks something the wave needs | `/wave-plan <plan folder>`<br>`$wave-plan <plan folder>` |
| `tier-missing` | no model of a task's tier exists in this environment | re-slice, or run from an environment that has it |
| `tier-mismatch` | a task-mode session runs a model below the task's tier, or cannot tell its model (`layout.md`, "Tier gate") | run the task again in a fresh session with a model of its tier |
| `capability-missing` | a needed capability is missing and task mode cannot help | see "Environment capabilities" |
| `git-read-only` | a git write is refused and cannot be approved: the escalated command is refused too, or the session cannot ask (`layout.md`, "Vendors", "Git writes in Codex"); also when a task returns this stop | the `next:` of `layout.md`, "Vendors", "Permissions in Codex" |
| `manual-flow` | a coordinated run of a plan in manual flow | `/wave-run <plan folder> flow autonomous`<br>`$wave-run <plan folder> flow autonomous` |
| `target-unsafe` | autonomous flow cannot guarantee that merges stay on the integration branch (`layout.md`, "Integration target"); the line names the failed check | fix what the line names (free the integration branch, clean or remove its worktree), then run the same command again |
| `target-conflict` | merging `<main branch>` into the integration branch conflicts, a branch just created from `integration/all-features` included (`wave-run/autonomous.md`, "Integration target", step 2) | merge `integration/<name>` into `<main branch>`, or `<main branch>` into it, yourself; for a branch just created: in the worktree of `integration/all-features` run `git merge --no-ff <main branch>`, resolve and commit; then run the same command again |
| `target-unmerged` | the flow form switches to manual while the integration branch has commits `<main branch>` lacks | review `git diff <main branch>...integration/<name>`, merge it yourself, then run the flow form again |
| `red-before-wave` | a feature check is red after merging `<main>` in, before the wave | the user decides: fix or re-plan |
| `red-after-merge` | a task stays red after 2 attempts | `/wave-plan <plan folder>`<br>`$wave-plan <plan folder>` (the task is ⚠️) |
| `design-conflict` | a merge conflict would change a plan solution | the user decides |
| `not-ready` | the merge form names a feature that is not `👀 review` and not merged by the user | `/wave-status <plan folder>`<br>`$wave-status <plan folder>` |
| `nothing-to-run` | no wave is ⬜ or ❌ and no feature is `👀 review` | `/wave-status <plan folder>`<br>`$wave-status <plan folder>` |

`main-dirty` is not a stop: the approved feature keeps `👀 review` with `Waiting for: main-dirty`; the report gives
the reason, and `/wave-run <plan folder> merge <F-ID>` · `$wave-run <plan folder> merge <F-ID>` merges it once
`<main checkout>` is ready (see `wave-run/merge.md`).

## Fix loop

When a task's work must change — uncommitted changes, a red check, a conflict that needs the task's logic, a
missing report block — send the request (what to commit, the error text, or the conflict description) to the
same subagent, or its replacement ("Environment capabilities", row "continuing a subagent"). It commits on its
branch (a direct task: on the feature branch); merge a task branch again, then repeat the check that failed. A red
check gets at most 2 attempts per task; then the task is ⚠️ with a problem entry, and if no other task can
continue, stop `red-after-merge`. Without a subagent to send it to (a coordinated run, or a resume in a session
without subagents), the request becomes a fix request for a task-mode session (`task-mode.md`, "Fix requests");
each counts as an attempt.

## Steps

### 1. Readiness check (read-only, except a plan-defect entry)

- Find the tracking worktree: `git worktree list`. If `plan/<plan>` exists, read the plan folder there;
  otherwise read it from `<main>`.
  When the plan folder is missing in the main checkout (a plan of autonomous flow, `layout.md`,
  "Planning in autonomous flow"), first find its tracking branch among `plan/*`: use the branch where
  `git cat-file -e <branch>:<plan folder>/README.md` succeeds and the README slug matches the branch name after
  `plan/`. Read the plan folder from that branch.
- **Extra files.** Read `task-mode.md` when the arguments are `… task <ID>`, when this wave's Execution ends with
  `Waiting: task mode …`, or when the capability check below sends a task to task mode. Read `merge.md` when the
  arguments are `merge <F-IDs>`, when no wave is ⬜ or ❌, or in step 10 when the user approves a feature. Read
  `report.md` right before every final report (a finished wave, a stop, a task-mode wait, a merge), again each
  time. Read `autonomous.md` when that README has
  `Flow: autonomous`, or the arguments are `flow …`. Read the flow here, once, and keep it for the whole run.
  Read nothing else of the `wave-run` folder. For the flow form, follow "Flow form" of `autonomous.md` here
  instead of the wave steps below.
- A wave of this plan is 🔄 → stop `wave-running`, unless it is this wave and its Execution ends with
  `Waiting: task mode …` (resume, see `wave-run/task-mode.md`). A task-mode session uses the checks of
  `task-mode.md` instead and does not start another coordinator.
- Autonomous flow: the integration-target checks of `autonomous.md`, "Integration target", step 1. They take the target claim.
- Read `README.md`, `waves/w<NN>.md` of this wave and `problems.md` (if it exists). Nothing else of the plan:
  the wave file holds everything the wave needs. If something is missing (a prompt, a file list, a dependency),
  that is a defect of the plan — stop `plan-defect` (see "Stops") and do not search other wave
  files, `history.md` or `archive/` for it.
- All earlier waves of this plan are ✅, ⚠️ or ➖ on the tracking branch. Otherwise stop `earlier-wave-open` and
  say which one. Waves of the same plan never run in parallel; waves of different plans may.
- Detect the environment capabilities above and check every task's tier and `Needs`. A task that cannot use
  a subagent uses task mode. If no model of its tier exists in the environment, stop `tier-missing` before
  creating anything. If a needed capability is missing and task mode cannot help, stop `capability-missing`.
- Task branches or task worktrees of this wave already exist (`git branch --list "task/<plan>/*-w<N>-*"`) →
  show them and ask whether to continue from them, delete them, or stop `leftover-branches`. Never reuse them
  silently. A task-mode resume expects its prepared branches and checks them in step 5 instead.
  Autonomous flow: `wave-run/autonomous.md`, "Points of steps 1–6".
- Open entries in `problems.md` (if any) that concern this wave's tasks or their features (and are not `→` a task
  of this wave): show them and ask whether to proceed. If the user declines, stop `open-problems`.
  Autonomous flow: `wave-run/autonomous.md`, "Points of steps 1–6".
- A feature branch merged into `<main>` (`git branch --merged <main> "feat/<plan>/*"`) whose README row is not
  `✅ merged` (the user merged it, or a run was interrupted): write `✅ merged`, an empty `Waiting for` and the hash
  of the merge (`layout.md`, "Feature review") into the README in the "wave N started" commit. In autonomous flow,
  resolve `<main>` for this check as `autonomous.md`, "Integration target", step 1 says.
- Every feature that the wave file's `Depends on:` line names as `F<k> merged` is `✅ merged` (counting the repair
  above). Otherwise stop `feature-unmerged`, name the feature and its branch, and give its merge command.
- Uncommitted changes in the main checkout do not matter at this step; do not touch them.

### 2. Tracking worktree

- Autonomous flow: first `autonomous.md`, "Integration target", step 2.
- If there is no `plan/<plan>` branch: `git worktree add -b plan/<plan> ../<repo-folder>.worktrees/<plan>-plan <main>`.
- If the branch exists without a worktree: `git worktree add ../<repo-folder>.worktrees/<plan>-plan plan/<plan>`.
- In the README set the wave to `🔄 since <YYYY-MM-DD HH:MM>` in "Waves", its tasks to 🔄 in "Tasks", their
  features to 🔄 in "Features" (if ⬜), and apply the interrupted-run repair from step 1. The wave file's
  "Execution" gets `Started <YYYY-MM-DD HH:MM>.` (the run's start time from the clock) and `Capabilities: …` in the same commit on the tracking
  branch: `Plan <plan>: wave <N> started`. A task-mode resume keeps the existing start record.
- Do not merge features that are `👀 review` from earlier runs: they wait for the user (step 9 offers them again).
  Autonomous flow: they go to "Auto-approval" of `autonomous.md` after step 8.

### 3. Feature worktrees

For each feature that has a task in this wave:

- No feature branch yet: `git worktree add -b feat/<plan>/<feature> ../<repo-folder>.worktrees/<plan>-<feature-id> <main>`.
- Branch exists without a worktree: `git worktree add <path> feat/<plan>/<feature>`.
- Bring it up to date: in the feature worktree `git merge <main>` (this brings in features merged since,
  which later tasks may rely on), resolve conflicts as in step 6, run the check command. Known failures listed for
  this branch in the README or the wave file do not count. Any other red test here is a problem of the feature
  before the wave: record it and stop `red-before-wave` for the user's decision (autonomous flow:
  `autonomous.md`, "Points of steps 1–6"). A red test the plan does not list while an open entry names it is a
  plan defect: stop `plan-defect`.
- Write the feature branch into the "Branch" column of "Features".

### 4. Launch groups and placement

| Rule | What it says |
|---|---|
| Launch groups | Group 1 is every task whose `After` is `—`. A task starts when every task in its `After` is in its feature branch and the check command is green. A group launches at once, up to the parallel limit; the rest start as earlier tasks return. Without parallel subagents, its tasks run one after another with the same worktrees and checks. |
| Placement | A task runs **direct** (feature worktree, feature branch) unless another task of its feature is in the same group; then each such task gets a task worktree and branch (`layout.md`, "Names"). Direct tasks of different features may share a group. |
| Task mode | A task that step 1 sent to task mode is prepared in its worktree but not launched (`task-mode.md`). It gets no launch header: `task-mode.md`, "Commit rules", repeats the header's commit rules, so change both together. |

Autonomous flow: before each launch group, skip tasks as `autonomous.md`, "Skipped tasks", says.

For every task that needs a task worktree:

```bash
git worktree add -b task/<plan>/<feature-id>-w<N>-<task> ../<repo-folder>.worktrees/<plan>-w<N>-<task-id> feat/<plan>/<feature>
```

Built-in worktree isolation may be used instead, as long as the task starts from its feature branch head and
ends committed on its own branch named as above. For a direct task, note `H = git -C <feature worktree> rev-parse HEAD` before launch.
Model = the task's complexity tier. Launch each task as a subagent with this header followed by its code block from the wave file **verbatim**
(the first line only for a `medium` or `high` task, the second only for such a task where the vendor states no model
ID: `layout.md`, "Tier gate"); the `Git writes:` line is there only in Codex (`layout.md`, "Vendors", "Git writes in
Codex"):
Fill in every `<…>` of the header before launching: `<plan>` is the README header's `slug:` value, never the
project's name, the README title or the plan folder name (`layout.md`, "Names").

```
Required tier: <complexity> — <models of that tier or higher>. Stop if this session runs a weaker model.
Model lookup: this environment states no model ID; before reading or changing anything, run this command and take its one output line as the exact model you run on: <command>
Working folder: <absolute task worktree path, or the feature worktree for a direct task>.
Branch: <task branch, or the feature branch for a direct task> (already checked out).
Report language: <the language of the user's messages in this session>. Everything you write to the
repository (code, comments, docs, commit messages) is in English, even where the existing text is not.
Git writes: when the sandbox refuses a write (.git, a ref, a file or a check in a worktree), run the same command again with escalated permissions; asking for them is not a question to the user. If that is refused too, or this session cannot ask for them, stop with "Stop git-read-only: <the refused path> — next: <the command to run again>". Never work around a refusal.
Plan folder (read-only): <absolute path of the plan folder in the tracking worktree>. Read only the files of
it that the task names (paths are relative to the plan folder); do not read other waves, history or archive.
Work only in the working folder. Do not edit anything under plans/. When done, commit your changes on this
branch: add every file you created or changed for the task by name (git add <file> …; never git add -A, git add .
or git commit -a), and never commit generated files (bytecode, caches, build or test output). Use the message
"<plan> <feature-id> / <task-id>: <short>" for every commit, copying its start "<plan> <feature-id> / <task-id>: "
exactly (<plan> is the plan's slug, not the project's name), and end it with one trailer block: a blank line, then
"Wave-Model: <the exact model ID you run on>" and any other trailer (Co-Authored-By …) on the lines right
after it, with no blank line between them. Write the message and every file as UTF-8 without a byte order
mark: commit with git commit -m "<subject>" --trailer "Wave-Model: <model ID>" (one more --trailer per other
trailer, -m "<body>" before them when you need one), or with git commit --file <file> where the file was
written without a mark (bash printf; PowerShell [System.IO.File]::WriteAllText(<path>, <text>)); never write
a message or a file with Windows PowerShell's Set-Content, Out-File or >, which add the mark. Do not switch
branches, do not
merge, do not push, do not touch other worktrees or the main checkout.
End your report with exactly this block (one item per line, "none" when empty):
Model: <the exact model ID you run on>
Done: <what changed for the user or the project, in one or two plain sentences, not file names>
Try: <the actions specific to this change that show it works → what one should see; not how to build, start or test the project; "none" when nothing is visible>
Changed: <files>
Checked: <command> → <result>
Not checked: <what, and why>
Problems: **[wave <N> / task <ID> / feature <F>] <essence>** — where: <file:line>; expected / got; proposal: <…>
```

- Tasks needing task mode: record the direct-task head `H` or the task branch, finish and check other runnable tasks, then commit the waiting record and give commands as in `task-mode.md`; only tasks whose `After` is satisfied may run, and after resume continue with the next ready group, waiting for a task-mode dependency before its dependants.
- Wait for all tasks of the group without summarising or predicting results before they arrive, then check them in step 5 and merge and check in step 6 before starting dependent tasks.

### 5. Check each task

- A task whose reply is `Stop git-read-only: …` is not a failed attempt: no fix loop and no problem entry. The task is
  ❌ and the run stops `git-read-only`.
- Task branch: `git log feat/<plan>/<feature>..<task branch>` shows the work is committed. Uncommitted changes left in a task worktree: use the fix loop and ask it to commit.
- **Scope.** List every path that any commit of the task touched, including a file added and removed again:
  task branch `git log --no-merges --name-only --format= feat/<plan>/<feature>..<task branch> | sort -u`;
  direct task `git -C <feature worktree> log --no-merges --name-only --format= H..HEAD | sort -u`. A path is in
  scope when it equals a path in backticks of the task's `Files` cell in the wave file's task table, or lies
  under such a path that ends with `/`; a path under `plans/` is never in scope. Any other path is an
  out-of-scope edit.
- Direct task: `git -C <feature worktree> status --porcelain` shows no change to a tracked file and no untracked
  path that is one of the task's files (otherwise use the fix loop and ask it to commit its files); untracked
  generated files (bytecode, caches) stay uncommitted. `git log H..HEAD` is not empty.
- **Tier gate** (`layout.md`, "Tier gate"): read the `Wave-Model` trailer of every non-merge commit of the task with
  `git log --no-merges --format="%h %(trailers:key=Wave-Model,valueonly)" <range>`
  (task branch: `feat/<plan>/<feature>..<task branch>`; direct task: `H..HEAD`).
  A commit whose line shows no model has no trailer, even when its message shows a `Wave-Model` line outside
  the last paragraph. A subagent that replied
  `Stop tier-mismatch`, a missing trailer, an unknown model or a model below the task's tier → the work is not
  accepted: do not merge the task branch (direct task: undo it with `git revert --no-edit H..HEAD`), the task is
  ⚠️ with a problem entry `below tier: <model> ran a <tier> task`, and it runs again on a model of its tier (a
  new subagent, or task mode). Never use the fix loop to repair such work.
- **Byte order mark.** `<base>` and `<tip>`: `H` and `HEAD` in the feature worktree for a direct task;
  `git merge-base feat/<plan>/<feature> <task branch>` and the task branch otherwise. The task has a mark when
  `git log --no-merges -P --format=%h --grep='\A\x{FEFF}' <base>..<tip>` prints a commit, or when
  `git grep -I -P -l '^\x{FEFF}' <tip> -- <files>` lists a path that `git grep -I -P -l '^\x{FEFF}' <base> -- <files>`
  does not list (compare the paths after the `<rev>:` prefix), where `<files>` is the output of
  `git diff --name-only --diff-filter=AM <base> <tip>` (no files → no file check). A task with a mark: fix loop —
  rewrite those files without the mark, then `git reset --soft <base>` and commit the task again as one commit as the
  header says; then check it again from the scope bullet.
- **Commit subject.** List `git log --no-merges --format="%h %s" <base>..<tip>` (`<base>` and `<tip>` as in the
  bullet above). After the hash and one space every line must start with `<plan> <feature-id> / <task-id>: `, compared
  character by character, `<plan>` being the README header's `slug:` value. Auto-approval picks a task's commits by
  this start (`layout.md`, "Flow", "Auto-approval", condition 4), so a commit named otherwise escapes it. Do not check
  with `git log --grep`: it also matches lines of the body. Another start, when every path of the task is in scope:
  fix loop — `git reset --soft <base>` and commit the task again as one commit as the header says, keeping a task-mode
  report paragraph; the request names the exact start and `<base>`; then check it again from the scope bullet. A task
  with an out-of-scope path is never rewritten (below).
- Run the direct task's check command. A failure: use the fix loop.
- Out-of-scope edits or unusable direct work: one entry in `problems.md`,
  `out of scope: <paths> (<commit hashes>)` for a scope failure, then ask the user. An out-of-scope path is
  never cleaned up instead: no commit that deletes or restores it, no amend or rebase, no fix loop for it. The only undo
  is `git revert --no-edit H..HEAD` for a direct task (never `git reset --hard` the feature branch without the
  user's explicit OK) and leaving a task branch unmerged.
  Autonomous flow: `autonomous.md`, "Points of steps 1–6".
- Read the report's final block, ignoring `none` values. For a task run in task mode, the block is the paragraph of
  `Done:`/`Try:`/`Not checked:`/`Problems:` lines in the body of its last commit
  (`git log -1 --format=%B <last commit of the task>`, `task-mode.md`). Every `Not checked:` line not covered by a later task, and
  every `Problems:` line, becomes one entry of `problems.md` (add the ID, `status: open`). A report without the
  block, or with an empty `Done:`: ask the same subagent for it once (fix loop); still missing → one entry
  `report block missing`. Keep `Done:` and `Try:` for the feature's review brief (step 8).

### 6. Merge task branches and check features

In each feature worktree, merge only task branches, in task-table order. Direct tasks have nothing to merge.

```bash
git merge --no-ff <task branch> -m "Merge <plan> <feature-id> / <task-id>"
```

- Conflicts: resolve them yourself when the resolution is mechanical (both sides added independent lines, imports, list entries). When it needs understanding of either task's logic, use the fix loop for the later task with the conflict description (it merges the feature branch into its branch and resolves), then merge again. A conflict that changes a plan solution → stop `design-conflict` and ask the user.
  Autonomous flow: `autonomous.md`, "Points of steps 1–6".
- Run the check command from the prompts (build + tests) in every feature worktree touched. Known failures
  from the README and the wave file do not count.
- A new failure: find by files whose task it is and use the fix loop, passing the error text.
- A failure that appears only after merging (each task branch is green alone) is an integration problem: fix it yourself on the feature branch if it is small and mechanical; otherwise use the fix loop for the task whose files are involved; record it in the log either way.
- After a task branch is merged and green: `git worktree remove` its worktree and `git branch -d` its branch.
  Keep the worktree and branch of a ⚠️ or ❌ task.

### 7. Prepare ready features for review

Determine each feature's current outcome: all its tasks in all waves must be ✅ or ➖ and its feature check must
be green. Otherwise it remains 🔄 in progress, or ⚠️ blocked if a task is ⚠️ or ❌. For each feature whose tasks
are now all ✅ or ➖:

1. In its feature worktree (if it is gone: `git worktree add <feature worktree path> feat/<plan>/<feature>`, path
   from `layout.md`, "Names"): `git merge <main>` if `<main>` moved, resolve conflicts as in step 6, run the
   **full** check command. With `<main>` merged in, the review diff shows only this feature.
2. Green → the feature becomes `👀 review` with `Waiting for: review`. Red → it becomes ⚠️ blocked with a new
   problem entry.
3. Green → write its full review brief into `reviews/<feature>.md` in the tracking worktree, from the template of
   `wave-plan/templates.md`: keep "Tasks" (step 8 adds this wave's lines) and fill the other sections. "How to
   test" follows the rules of the review block (`layout.md`, "Feature review"): the steps specific to this
   feature from its README "How to try" line and the `Try:` lines of its tasks (kept in the brief by earlier waves,
   and from this wave's reports); drop duplicates, steps that need a later feature, and every build, launch or
   test-suite step.
   In "Worth a look" also copy every README "Assumptions" line `Assumed (autonomous, not asked) · F<k>: …`
   of this feature (`layout.md`, "Assumed readings").

Merge nothing into `<main>` in this step: a ready feature waits for the user's approval (step 10).

### 8. Record and commit on the tracking branch

After a task-mode wait, reach this step on resume once the waiting tasks are checked and merged.

- README "Tasks": ✅, or ⚠️ with its entry IDs (open problem), or ❌ (not done).
- Review briefs: for each ✅ task of this wave, add one line to "Tasks" of `reviews/<feature>.md`
  (`<task-id> (wave <N>) — <Done:>`), and keep its `Try:` line under "How to test" as `- <task-id>: <Try:>` until
  step 7 writes the full brief; create the file from the template with the feature's first ✅ task. A ➖ task gets
  `<task-id> — ➖ <reason>`.
- README "Waves": ✅ — all tasks ✅ and checks green; ⚠️ — done but with open problems (name them);
  ❌ — a check red or a task not done (the wave must be re-run or re-planned).
- README "Features":
  - 🔄 in progress — some of its tasks are not ✅/➖ yet (later waves, or ⚠️/❌ now);
  - 👀 review — all its tasks in all waves are ✅ or ➖ and the feature check is green (step 7); it waits for the
    user's review;
  - ✅ merged — merged by `wave-run/merge.md`, or merged by the user and recorded in step 1; write the short
    merge hash into "Merged";
  - ⚠️ blocked — one of its tasks is ⚠️ or ❌, or the user rejected it in review: it is not merged until the
    problem is fixed (re-plan adds fix tasks to the same feature) or the user explicitly says to merge it as is.
- Update `Waiting for` of every feature with a task in this wave: `wave <N>` (its next tasks), `I<n>` (an open
  entry), `review` (ready, waits for the user's review and approval), or `user: <question>`. Empty once merged.
- New problems: append entries to `problems.md` with the next IDs (update `Next ID`), in the format of
  `layout.md`; create the file with the first entry. For every feature a new entry concerns, count its earlier
  re-plans: the README `Re-plans:` sub-items whose `fixes:` part names it (`layout.md`, "Re-plan escalation");
  the report shows the count.
- Closed problems: every open entry this wave fixed or verified (its `→ task Y` tasks are now ✅, or a check of
  this wave verified it) gets its closing status and moves to "Closed problems" of the wave file where it was
  found. Then update every earlier task, wave and feature it concerned, as `layout.md` says
  (`⚠️` → `✅ (fixed by Y, wave N)`).
- Wave file "Execution": `Finished <YYYY-MM-DD HH:MM>.` from the clock (`layout.md`, "Run times"), feature heads before and after, merge commits, check results, conflicts and how
  they were resolved, anything a later reader needs. Keep it factual and short. A stopped wave ends with its
  `Stop <code>: … — next: …` line as specified in "Stops".
- Run the **status check** (script, `layout.md`, "Statuses") over the README; fix what it finds. Archive if eligible (`layout.md`, "Archive").
- Make **one** commit: `Plan <plan>: wave <N> done`, adding `; <feature IDs> ready` when any became ready,
  `; <feature IDs> merged` when step 1 recorded a merge by the user, and `; archived` when archived. A stopped wave
  uses `Plan <plan>: wave <N> stopped`.
- Only if step 1 recorded a merge, make **one**
  `git -C <main checkout> merge --no-ff plan/<plan> -m "Plan <plan>: status after wave <N>"`.
  The tracking branch only changes `plans/`, so this merge has no code conflicts.
- Remove the worktrees of features recorded as merged and `git branch -d feat/<plan>/<feature>`. Keep the worktree
  and branch of a ready feature: the user reviews and checks it there. In autonomous flow, keep a recovered
  auto-merged feature's branch as in `autonomous.md`, "Auto-approval".
- When the plan is archived: remove the tracking worktree and `git branch -d plan/<plan>`. A plan whose features are
  all merged but which has open entries keeps its tracking branch and worktree (it waits for a re-plan).
- Autonomous flow: then run "Auto-approval" of `autonomous.md`.

### 9. Report to the user

Read `wave-run/report.md` now, also when it was read earlier in the session, and print the wave report exactly as
its template shows: the stop line (if any), the waves, tasks and features tables, merges and checks, problems, the
review block of every `👀 review` feature, the next command, the merge questions of step 10 and the times line. The
format is part of the user's request: never retell it as prose, drop a section or replace a review block with a
link. Check the report against the template before sending it.

### 10. Ask about each ready feature

Autonomous flow: skip this step; "Auto-approval" of `autonomous.md` ran after step 8.

Ask once per `👀 review` feature, at the end of the report, with the merge question of `wave-run/report.md`. Then
wait for the answer. Read `wave-run/merge.md` before acting on it.

| Answer | What happens |
|---|---|
| approves the merge of named features (`merge F1`, `merge F1 F3`; "yes" when one feature was offered) | "Merge one feature" of `wave-run/merge.md` for each, in "Features" order, then its "Record" |
| `problems F<k>: …` | "Rejection" of `wave-run/merge.md`, then its "Record" |
| `later`, no answer, or an answer about something else | nothing changes: the feature keeps `👀 review`, `Waiting for: review` |
| "yes" or "ok" when several features were offered | ask which features |

Never treat silence or a general approval of the wave as approval of a merge.

The coordinator is always medium.
