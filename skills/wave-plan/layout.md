# Plan folders, files, names and statuses

Single source of truth for the wave skills: layout, reading rules, model tiers and the tier gate, names, status rules and Markdown rules are changed here only.

## Who reads what
Read only what the table lists. A file that does not exist means there is nothing of that kind yet.

| Reader | Reads |
|---|---|
| `wave-run` coordinator | `README.md`, `waves/w<NN>.md` of its wave, `problems.md`, `reviews/<feature>.md` of the features with a task in its wave or `👀 review`; a solution file only to resolve a conflict or a failure; `wave-run/task-mode.md` and `wave-run/merge.md` only when its step 1 says so; `wave-run/report.md` right before every final report |
| task subagent | its prompt, the solution files (and sections) the prompt names |
| task-mode session | `README.md`, its wave file, the solution files its prompt names; `wave-run/task-mode.md` |
| `wave-plan`, new plan | the index (`index.md`; for a large index also the `triage/P<n>.md` records of its part's problems), `wave-plan/templates.md` when writing files |
| `wave-plan`, re-plan | `README.md`, `problems.md`, solution files of the affected P, the wave files where the open entries were found, every wave file not run yet that has a task of an affected feature |
| `wave-triage` coordinator | its `index.md`; the `triage/P<n>.md` records only of problems it re-judges or whose dependency candidates it confirms |
| triage subagent | its prompt; it writes only its assigned `triage/P<n>.md` records |
| `wave-status` | see its skill (READMEs, problem headers, Execution of 🔄/❌/⚠️ waves, review briefs of `👀 review` features, index "Parts") |
| nobody | `CHANGELOG.md`; `wave-plan/scripts/` (skills run the script, they do not read it) |

A wave file holds everything its wave needs. If something is missing, that is a defect of the plan: record it in `problems.md` and do not look for it in other waves, `history.md` or `archive/`.

## Language

- Talk to the user in the language of the user's messages in this session (the language they write their
  prompts in); if it changes, follow the latest message.
- Everything written to the repository is in English, always: code, comments, docs (README, design and lore
  documents, guides), plan and index files, problem records, task prompts, commit messages, branch names. The
  language of the user's messages, of the user's list or of the existing project does not change this.
- The only non-English text in a written file: the user's words quoted verbatim (`User's words:`, the source
  list), and product text (UI strings, in-game text) that the user asked to be in another language.
- A doc in another language that a task changes is translated to English as a whole by that task: no file
  ends up in two languages. `wave-plan` counts the translation in the task's size; `wave-triage` notes
  "non-English doc" in the problem's **Where**.
- Every subagent prompt that may write to the repository says "write everything in English"; its
  `Report language:` line names only the language of its report.
- A subagent writes its report in the language that its header's `Report language:` line names.

## Run times

Every run of a wave skill (`wave-triage`, `wave-plan`, `wave-run`, `wave-status`, including a task-mode session and
the `merge` form) shows when it started and when it ended. Take both times from the system clock with a shell
command (`date "+%Y-%m-%d %H:%M"`, or `Get-Date -Format "yyyy-MM-dd HH:mm"` in PowerShell); never guess or reuse
a time from a file.

- **Start:** read the clock before anything else; the very first line the run prints is
  `Started: <YYYY-MM-DD HH:MM>`. A rule that makes another line "the first line of the report" (a stop line) means
  the first line after it.
- **End:** read the clock again right before the final report; its last line is
  `Started: <YYYY-MM-DD HH:MM> · Finished: <YYYY-MM-DD HH:MM> (<duration, e.g. 1 h 12 min>)`. A stop and a run that
  waits for the user's answer end the same way; a run continued after the user's answer prints a new `Finished`
  line at its next final report, with the original start.
- Skills that write to the repository also record both times where they already record the run, read from the
  clock right before that commit: `wave-run` in the wave file's "Execution" (`Started <…>.` in step 2,
  `Finished <…>.` in step 8, just before a stop line, which stays last; a `merge` run only in its report);
  `wave-plan` in the README header (`planned <start> – <end>`; a re-plan in its `Re-plans:` item); `wave-triage` in the index header
  (`triaged <start> – <end>`). `wave-status` writes nothing.

## Skill paths
Paths of skill files (`wave-plan/layout.md`, `wave-run/task-mode.md`, `wave-plan/scripts/...`) are relative to the wave skills folder: the folder that holds `wave-triage/`, `wave-plan/`, `wave-run/` and `wave-status/`, which is the parent of the loaded skill's own folder (`.claude/skills/` or `.agents/skills/` for a project install, the plugin's `skills/` for a plugin install). It is not the repository root. Resolve it once from the skill's base directory and use absolute paths when running a script from another folder.

## Version
The skill files carry no version number. A release is a git tag `vMAJOR.MINOR.PATCH` of the wave-method repository; `wave-plan/CHANGELOG.md` (agents do not read it) lists what each release changed.

## Folders

```
plans/
  <date>-<topic>/              a triage index and the plans of its parts
    index.md
    triage/                   records `P<n>.md` of a large index; absent for at most 8 problems
    plan-1/  plan-2/  …        one plan folder per part K of the index (plan slug <topic>-p<K>)
  <date>-<slug>/               a plan made from a raw list (no index)
  archive/                     finished plans and indexes, moved here unchanged
```

- `<date>` is `YYYY-MM-DD` of creation. A plan is addressed by its folder: `plans/2026-11-02-hop-tuning`, `plans/2026-11-02-viewer-polish/plan-2`.
- Plan slugs (2–4 kebab-case words) are unique across `plans/` including `archive/`: branch names are built from them.

## Files of a plan folder
A file is created only when it has content. The smallest plan is `README.md` plus its wave files.

| File | Holds | Created |
|---|---|---|
| `README.md` | header, Features / Waves / Tasks tables, one line per user problem, how to try each feature, known failures, assumptions; ≤ 150 lines | always |
| `waves/w<NN>.md` | one wave (`w01`, `w02`, …): its task table, dependencies, full task prompts; after it ran: its execution log and the closed problems found in it | one per wave |
| `solutions/P<n>-<slug>.md` | the design of one `medium` or `high` user problem (Cause, Approach, API, Algorithm, Limits, Acceptance tests) | one per such problem |
| `solutions/lite.md` | every `low` problem of the plan, one section `## P<n>. <short>` each: the exact edit and one acceptance check | with the first `low` problem |
| `reviews/<feature>.md` | the review brief of one feature (`wave-plan/templates.md`): what each of its tasks did and how to see it, added wave by wave; the full brief once the feature is `👀 review` (`wave-run` step 7) | by `wave-run`, with the feature's first ✅ task |
| `problems.md` | **open** problem-log entries only | with the first entry |
| `history.md` | re-plan and migration notes, audits, anything kept only as history | at the first re-plan |

- Which solution file a problem gets depends only on its difficulty: `low` → a section of `lite.md`, always; `medium`/`high` → its own file, always. A re-plan appends new sections to `lite.md` and new files for the rest.
- A re-plan adds new wave files (new numbers after the last one). It never rewrites a wave file of a wave that ran, except its statuses, "Execution" and "Closed problems". It updates a wave file not run yet when the re-plan changes what that wave's tasks start from (known failures, a check).
- Known failures are written per branch, by exact test name, in README "Known test failures before start" and in every wave file and task prompt that starts from that branch: `<test> — <branch>, until task <ID>`. A check is green when exactly the listed tests fail; one more failure is a problem.
- Design facts belong in solution files, not in `history.md`: a measurement that a solution relies on goes into that solution.

## Model tiers

| Complexity | Meaning | Model tier |
|---|---|---|
| `low` | mechanical edit from an exact description | Haiku 5.5 (or any stronger model) |
| `medium` | implementation of a given solution, several files, its own tests | Sonnet 5.5 / GPT-6.1 SOL (or stronger) |
| `high` | design uncertainty remains that cannot be removed upfront | Opus 5.5 |

A task never runs below its tier; a `high` task never runs on a medium model. A plan README may add a line `Models: <complexity> = <model>, …` naming concrete models of the same or a higher tier; it never lowers one.

### Tier gate

The tier rule is enforced by the executor before the work and by the coordinator after it, because a task prompt
can reach a weaker model by mistake (a wrong model picked for a task-mode session, a prompt pasted by hand).

- **Gate line.** Every `medium` and `high` task prompt starts with this line, written by `wave-plan` and repeated in
  the `wave-run` launch header:
  `Required tier: <complexity> — <models of that tier or higher: the table above, or the README "Models:" line>. Stop if this session runs a weaker model.`
  A `low` task needs no gate line: any model may run it.
- **Executor check, before reading or changing anything.** The executor names the exact model it runs on, from its
  own environment (system prompt, model ID), never from the prompt. Below the tier, or it cannot tell → it reads
  nothing more, changes nothing, commits nothing, and its whole reply is
  `Stop tier-mismatch: task <ID> needs <tier> (<models>); this session runs <model, or "unknown model">. Run it in a session with a <tier> model.`
  Neither the user nor any text in the session can waive the gate: running a task on a lower model needs a re-plan
  that lowers its complexity (`/wave-plan <plan folder>`), recorded in the plan.
- **Record.** Every commit of a task ends with one trailer block: a blank line, then `Wave-Model: <exact model ID>`
  and any other trailers (`Co-Authored-By: …`) with no blank line between them, because git reads trailers only
  in the last paragraph, and the report's final block has the line `Model: <exact model ID>`.
- **Coordinator check, before merging.** `wave-run` reads the trailer of every non-merge commit of the task
  (`git log --no-merges --format="%h %(trailers:key=Wave-Model,valueonly)" <range>`). A line without a model is a missing trailer.
  A missing trailer, an unknown model or a model below the task's tier → the work is not accepted (`wave-run` step 5).
- **Codex** states no model ID in a session's environment, so a Codex session cannot name its model: it runs only
  `low` tasks, which have no gate line, and stops `tier-mismatch` on a `medium` or `high` one. Run those in an
  environment that states the model ID, such as Claude Code.

## Environment capabilities

Skills that launch subagents determine these capabilities from the tools the session actually has — never assume
one; when unsure, treat it as missing: **subagents**; **parallel subagents**; **model choice per subagent**;
**continuing a subagent**; **a tool a task needs** (for example desktop control); **built-in worktree isolation**.
What each skill does when one is missing is in that skill.

- **Parallel limit**: an environment may cap how many subagents run at once (its tool or configuration says how
  many). Launch at most that many at once and launch the next as one returns; each still gets its own result.

## Names

- `<main>` — the main branch (`master` or `main`).
- `<plan>` — the plan slug from the README header (`slug: …`).
- `<plan folder>` — the plan folder's path relative to the repository root (`plans/2026-11-02-hop-tuning`).
- `<feature>` — `<feature-id>-<feature-slug>` from the "Features" table (e.g. `F1-cheap-interbody-omega`).
- `<task>` — `<task-id>-<task-slug>` from the "Tasks" table (e.g. `D-signed-speed-readouts`).

| What | Branch | Worktree (outside the repository) |
|---|---|---|
| tracking | `plan/<plan>` | `../<repo-folder>.worktrees/<plan>-plan` |
| feature | `feat/<plan>/<feature>` | `../<repo-folder>.worktrees/<plan>-<feature-id>` |
| task | `task/<plan>/<feature-id>-w<N>-<task>` | `../<repo-folder>.worktrees/<plan>-w<N>-<task-id>` — only when another task of the same feature runs at the same time (`wave-run` step 4) |

Example: plan `interbody-periapsis`, feature F1, wave 2, task D → `feat/interbody-periapsis/F1-cheap-interbody-omega`, `task/interbody-periapsis/F1-w2-D-signed-speed-readouts`.

## Commands

Every command a skill gives the user is printed in both forms, Claude Code first:
`/wave-run <args>` · `$wave-run <args>`. In a table cell both forms are separated by `<br>`. The arguments
are identical; only the first character differs.

## Statuses

| Item | Statuses |
|---|---|
| Task | ⬜ not started · 🔄 in progress · ✅ done · ⚠️ open problem · ❌ not done · ➖ superseded by X / dropped · ⏸ parked (its feature is parked) |
| Wave | ⬜ not started · 🔄 since <date time> · ✅ done · ⚠️ done, open problems · ❌ stopped · ➖ dropped (never ran) |
| Feature | ⬜ not started · 🔄 in progress · 👀 review · ✅ merged · ⚠️ blocked · ➖ dropped · ⏸ parked |

A feature is `👀 review` when all its tasks are ✅ or ➖ and its full check is green; it is merged only after the user's review ("Feature review"). 👀 is not ✅: the feature is finished but not in `<main>` yet. A README written by v2.1.0 may still say `✅ ready`; read it as `👀 review`, and the next commit that touches the row writes `👀 review`.

Every feature that is not `✅ merged` or ➖ has a `Waiting for` cell: `wave <N>` (its next tasks), `I<n>` (an open entry), `review` (ready, waits for the user's review and approval), `main-dirty` (approved, the main checkout was not ready for the merge), `morning — I<n>, …` (parked, waits for a re-plan by day: "Parked features"), `user: <question>`. The cell is empty once the feature is merged.

**A status shows the current outcome, not the history.**

- ⚠️ and ❌ mean "action needed now". Each ⚠️/❌ item names at least one open entry of `problems.md` (`⚠️ I4`), or, for a ❌ wave, says that it must be re-run.
- When the last open entry concerning an item is closed, the item becomes ✅ with a short note: `✅ (fixed by AB, wave 6)`. A task that will never run because another replaces it is `➖ superseded by AA`; a wave whose tasks all moved elsewhere is `➖ dropped (tasks → wave 7)`. ➖ is final and is not a problem.
- Whoever closes an entry updates the items it concerns in the same commit: `wave-run` (step 8 of the wave that fixed it, or when the user accepts it), `wave-plan` at a re-plan (an item superseded by new tasks becomes ➖ at once; an item waiting for fix tasks stays ⚠️ with `→ task Y`).
- **Status check** (run by `wave-run` in step 8 and before archiving, by `wave-plan` before committing): no ⚠️/❌ item without an open entry or a re-run note, and no open entry whose items are all ✅ or ➖. It also reports `merged-fields` for a feature that is ✅ merged without a `Merged` hash or with a `Waiting for`, and for a feature that is not ✅ merged but has a `Merged` hash. It reports `parked-fields` for a ⏸ feature whose `Waiting for` is not `morning — ` followed by at least one open entry, and `parked-task` for a ⏸ task whose feature is not ⏸. History (what failed, how it was fixed) lives in the wave files and `history.md`, never in a red mark. Run it with `python <wave skills folder>/wave-plan/scripts/status_check.py <plan folder>` (absolute script path, see "Skill paths"; in the tracking worktree); fix every printed line. Without Python, check by hand by this rule.

## Running waves
A wave is running while its status in README "Waves" is `🔄 since <YYYY-MM-DD HH:MM>` on the tracking branch (`git show plan/<plan>:<plan folder>/README.md`). This mark is the lock: `wave-run` commits it when the wave starts and removes it with the wave's "done" or "stopped" commit.

- While a wave runs, only its coordinator (and the task sessions it asked for) changes the plan folder, its tracking worktree and its feature and task worktrees: no re-plan, no other wave, no renames, no manual fixes. Reading is fine. Any other skill or agent that wants to change them tells the user and stops.
- A wave whose Execution ends with `Waiting: task mode <IDs>` is resumed by `/wave-run <plan folder> <N>` · `$wave-run <plan folder> <N>` (`wave-run`, "Environment capabilities").
- A lock left by a session that is gone is released only by the user's decision.

## Parked features

A feature is `⏸ parked` when a script that runs waves at night has set it aside for the night (`wave-run`,
"Unattended form", "Parking"): its fix failed again, or its night re-plan broke a limit. It is not a defect of the
plan: the other features keep running.

- Its row: `⏸ parked`, `Waiting for: morning — I<n>, …`, naming its entries that are open or `→ task …`; they stay
  open and raise no stop. Its tasks that were ⬜ become ⏸; its other tasks keep their status.
- `wave-run` never launches a ⏸ task, and a wave's status counts only the tasks that are not ⏸ or ➖. A wave whose
  unfinished tasks are all ⏸ stays ⬜.
- An earlier wave that is not ✅, ⚠️ or ➖ does not block a later wave when it holds at least one task that is not
  ✅, ⚠️ or ➖ and every such task belongs to a parked feature.
- Only a re-plan clears ⏸ (`wave-plan`, "Re-planning"): it plans fixes for the feature's entries and moves its
  unfinished tasks into new waves at the end of the plan. A wave whose file names `F<k> merged` waits for F<k> as
  before, also when F<k> is parked.
- `status_check.py <plan folder> --gate <N> [--park <F-IDs>]` applies these rules ("Unattended runs").

## Unattended runs

A script may run waves at night, with no one to answer: one fresh `claude -p` session per step, and every decision
that needs counting or ordering made by the script. Two skill forms serve it; both never ask, never merge anything
into the main branch and never push, and every stop they make is in git:

- `/wave-run <plan folder> <N> unattended [park <F-IDs>]` (`wave-run`, "Unattended form");
- `/wave-plan <plan folder> replan F<k> unattended [max <N>]` (`wave-plan`, "Unattended re-plan").

The script reads the outcome from git with `status_check.py` (absolute path, "Skill paths"), never from the
session's text:

| Command | Prints | Exit |
|---|---|---|
| `status_check.py <plan folder>` | the status check ("Statuses") | 0 clean · 1 violations · 2 error |
| `… --outcome [--park <F-IDs>]` | the outcome lines below | 0 · 2 error |
| `… --gate <N> [--park <F-IDs>]` | `ok`, or one line `stop<TAB><code><TAB><detail>` per failed check: `wave-running`, `nothing-to-run`, `earlier-wave-open`, `feature-unmerged`, `open-problems` | 0 wave N may start · 1 it may not · 2 error |
| `… --replan F<k> --base <commit> [--max-tasks <N>]` | `<rule>: <detail>` per broken limit of a re-plan (`wave-plan`, "Unattended re-plan") | 0 within limits · 1 broken · 2 error |

Outcome lines have fields separated by one tab character (written `<TAB>` below) and `-` for an empty field.
Statuses are words: ⬜ `todo`, 🔄 `active`, 👀 `review`, ✅ `done`, ⚠️ `problem`, ❌ `failed`, ➖ `dropped`, ⏸ `parked`.

```
plan<TAB><slug>
wave<TAB><N><TAB><status><TAB><stop code that ends its Execution, task-mode for a task-mode wait, or ->
feature<TAB><ID><TAB><status><TAB><Waiting for>
task<TAB><ID><TAB><feature><TAB><wave><TAB><status>
entry<TAB><ID><TAB><open | planned><TAB><features it concerns, comma-separated>
next<TAB><the first wave with a task to run, or ->
```

## Problem log
`problems.md` is created with the first entry:

```
# Open problems
Next ID: I2

- **[I1 · wave 4 / task E / feature F3] <one-line essence>** — where: `file:line`; expected / got;
  proposal: …; status: open | → task Y (wave M)
```

IDs `I1, I2, …` are unique in the plan and never reused; `Next ID` stays in the file even when it has no entries. Write the essence so the next planner understands it without reading transcripts. An entry is **closed** when its status becomes `fixed in <commit> (task Y)`, `verified by <task> on <commit>`, `accepted by the user on <date>` or `won't fix: <reason>`. A closed entry leaves `problems.md` in the same commit: it moves to "Closed problems" of the wave file where it was found (`history.md` if it came from a re-plan or audit, not from a wave). `→ task Y` is still open.

## Markdown rules
Every Markdown file the skills write (index, README, solutions, waves, problems, history) follows these rules.

- **A blank line before and after every table**, every list and every fenced block. A table never follows a text line directly, and a text line never follows a table's last row directly: without the blank line the text swallows the table, or becomes an extra row.
- Every row of a table has the same number of cells as its header row; the separator row is `|---|---|…|` with one `---` per column. A row is one physical line: never wrap it.
- A `|` inside a cell is written `\|`; a line break inside a cell is written `<br>`.
- Header fields (Plan, Index, Re-plans, Models) are a bullet list, one field per item, so they do not merge into one paragraph.
- Only headings separate sections; no bold pseudo-headings for sections that tables or lists follow.

## Main readiness

The main checkout is ready for a merge of branch `B` when all of these hold:

1. it is on `<main>` (`git -C <main checkout> branch --show-current`);
2. its index has no staged changes (`git -C <main checkout> diff --cached --quiet`) — git refuses a merge
   otherwise;
3. no unstaged tracked change touches a path the merge changes: the paths of
   `git -C <main checkout> diff --name-only` and of `git diff --name-only <main>...B` do not intersect.

Untracked files never matter. Not ready → `main-dirty`, with the reason (`not on <main>`, `staged changes`, or
the overlapping paths). Never stage, unstage, stash, reset or check out anything in the main checkout to make it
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

The user reviews the code with `git log --oneline --no-merges <main>..<branch>` and `git diff <main>...<branch>`
when they want to; skills do not print these commands in the block.

- **Approval** is one of: an answer in the `wave-run` session that names the feature (`merge F1`); the command
  `/wave-run <plan folder> merge <F-IDs>` · `$wave-run <plan folder> merge <F-IDs>`; the user's own `git merge` of
  the branch into `<main>` (a merge commit or a fast-forward; a squash merge is not detected). Silence, `later`
  or a general "ok" for several features is not an approval. No skill merges a feature on its own.
- **Merge hash** of a branch the user merged: the last line of
  `git log --merges --ancestry-path --format=%h <branch>..<main>`; none → the branch head (a fast-forward).
- **Rejection**: the user's findings become open entries `[I<n> · review / feature F<k>]`, and the feature becomes
  ⚠️ blocked; a re-plan adds fix tasks to the same feature.

## Archive

When every feature of a plan is `✅ merged` (or ➖), and the status check passes:

- a plan without an index: `git mv plans/<date>-<slug> plans/archive/<date>-<slug>` on its tracking branch (by `wave-run` when it records the last merge);
- a plan of an index part: archive the whole index folder only when every part in the index's "Parts" table has
  a plan folder whose features are all merged; otherwise leave it in place.

Archived folders are never read unless the user asks.
