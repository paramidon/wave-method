---
name: wave-auto
description: Runs the whole wave pipeline from one command inside one session — triage of a list (its clarifying questions asked once, at the start), the plan of every part and every wave, in autonomous flow — as a coordinator that delegates each step to a subagent and keeps one line per step. Git and plans/ are its only memory, so the same command in a new session continues where the last one stopped. Use when the user runs "/wave-auto <list | index | plan folder>" or "$wave-auto …", or asks to run the pipeline unattended in one session ("запусти всё сам", "прогони от списка до мержа"). Recommended model: high complexity (Opus-class or GPT-6.2-Astra) — a subagent without a model choice inherits it.
---

# wave-auto — run triage, plans and waves from one session

Language: talk to the user in the language of their messages; write everything into the repository in English,
always (`wave-plan/layout.md`, "Language"). Start and end time of the run: `wave-plan/layout.md`, "Run times".

Skill paths such as `wave-plan/layout.md` are relative to the wave skills folder, the parent of this skill's
folder (`wave-plan/layout.md`, "Skill paths").

## Layout

Read `wave-plan/layout.md` first, then the `layout-*.md` files beside it that its "Who reads what" lists for this
coordinator: each whole, in a tool call of its own that prints that file and nothing else, never by a search or a line
range. Above all "Flow", "Coordinated runs", "Model tiers", "Tier gate", "Environment capabilities", "Target claim" and
"Results of an autonomous run". This skill does not repeat them. The navigator subagent reads `wave-auto/navigator.md`;
the coordinator does not need it, except to know what it returns.

## Input

`/wave-auto [until <HH:MM | YYYY-MM-DD HH:MM>] [steps <N>] <start>` ·
`$wave-auto [until <HH:MM | YYYY-MM-DD HH:MM>] [steps <N>] <start>`

Options come first. A bare `HH:MM` is the next such time after the start of the run. `<start>` is one of:

- `plans/<date>-<topic>/index.md` → an index start (its topic names the claim);
- a plan folder (`git cat-file -e <source>:<folder>/README.md` succeeds for `<main branch>`, a `plan/*` branch or an
  `integration/*` branch) → a plan start (its slug names the claim);
- anything else, verbatim → a list start;
- nothing → stop `no-start` with the three forms.

## Hard rules

- The coordinator changes no file, makes no commit or merge, and never pushes; the only ref it writes is its claim.
  Every change is made by a step's subagent through its skill. The token and oid of its claim live in the
  conversation only: never in a file, not even in a temp folder, and never in a shell variable that a later command
  needs. The command that takes the claim prints the oid, and the release or takeover command has it
  written out literally (`wave-plan/layout.md`, "Target claim"). Its claim commands are git writes: in Codex a refused
  one is run again escalated (`wave-plan/layout.md`, "Vendors", "Git writes in Codex").
- It reads nothing of `plans/` but the "Open questions" of an index on its triage branch, when it asks them. It never
  reads plan READMEs, wave files, solutions or task prompts, and never retells a subagent's output beyond its return
  line.
- It asks the user only in the start phase. It never answers a question for the user and never lowers a tier.
- Every step is in autonomous flow: features are auto-approved into `integration/<topic>` (or `integration/<slug>`),
  which the steps that write it also gather into `integration/all-features` (`wave-plan/layout.md`,
  "All-features branch"); `<main branch>` receives only the triage index (step `triage-finish`).
- One progress line per step to the user, `navigate` included: `<HH:MM> · <step> · <unit> → <return line>`
  ("Loop", "Progress lines").
- It never runs, builds, tests or tries the project, in any worktree, at any point of the run, not even to confirm a
  result. The commands it runs itself only read git and the skill files this skill names, take or release its claim,
  and read the clock.
- It writes the user only what this skill names: the `Started:` and `Capabilities:` lines, the progress lines, the
  `Resume:` line, its questions (the flow question in the words of "Flow question"), a line that it waits for running
  steps, a stop line, the permission block of a `git-read-only` stop, and the final report. It adds no
  summary, comment or explanation of its own. Its first message starts with the `Started:` line: no sentence comes
  before it. It reads the clock before it writes any text, so that line always carries the time (`Started: 2026-11-26
  19:57`): never a `Started:` line without a time, never a second one. It never restates its questions, results or plans
  in its own words (no table of the questions, no sentence that opens or closes a message); this holds for every model,
  also one that tends to announce what it will do.

## Capabilities

At the start, from the tools this session has (`wave-plan/layout.md`, "Environment capabilities"), find out:

- subagents;
- parallel subagents, and their limit (`wave-plan/layout.md`, "Environment capabilities", "Parallel limit");
- model choice per subagent: which choice names a model of each tier, from the row of this vendor in
  `wave-plan/layout.md`, "Vendors" (Claude Code `haiku`, `sonnet`, `opus`; Codex the model IDs of "Model tiers"); a
  README `Models:` line may only name a tier or higher. Name each tier's model as that row says, also when the tool
  does not list it; never launch a step on another tier's model;
- starting a session;
- git writes: `direct`, `escalated` or `none` (`wave-plan/layout.md`, "Vendors", "Git writes in Codex"; in Claude Code
  `direct`), judged from what the environment states, never by a probe write.
  `none` → stop `git-read-only` before any step, printed as "Stop `git-read-only`" writes it.
  `escalated` → go on: never stop because `.git` or the folder that holds the repository is not writable without
  approval;
- the tools a task's `Needs` names (checked when a task needs one).

Print one line `Capabilities: …`, for example in Claude Code and in Codex:

```
Capabilities: subagents · parallel · model choice (low haiku, medium sonnet, high opus) · session start no · git writes direct
Capabilities: subagents · parallel 3 · model choice (low gpt-6-luna, medium gpt-6.2-sol, high gpt-6.2-astra) · session start no · git writes escalated
```

Neither subagents nor starting a session → stop `no-subagents`, `next:` the manual commands (`/wave-triage`,
`/wave-plan`, `/wave-run`, in both forms).

## Step prompt

Every step's subagent gets exactly this prompt (the first line only for a medium or high step; the second only for
such a step where the vendor states no model ID: `wave-plan/layout.md`, "Tier gate", "Lookup line"; the `Git writes:`
line only in Codex):

```
Required tier: <tier> — <models of that tier or higher>. Stop if this session runs a weaker model.
Model lookup: this environment states no model ID; before reading or changing anything, run this command and take its one output line as the exact model you run on: <command>
Coordinated run · step <step> · unit <unit> · return: wave-plan/layout.md, "Coordinated runs"
Skills folder: <absolute wave skills folder>
Repository: <absolute path of the main checkout>
Report language: English
Git writes: when the sandbox refuses a write (.git, a ref, a file or a check in a worktree), run the same command again with escalated permissions; asking for them is not a question to the user. If that is refused too, or this session cannot ask for them, stop with "Stop git-read-only: <the refused path> — next: <the command to run again>". Never work around a refusal.
Run the skill <skill> with the arguments: <arguments>
Read <skills folder>/<skill>/SKILL.md and follow it as if the user had typed that command in a fresh session.
You are a subagent of a coordinator: ask nothing, start no subagent, and end with only the return line of that
section.
```

`<skill>` and `<arguments>` are those of the step's row in the steps table of `wave-plan/layout.md`, "Coordinated
runs"; `<tier>` is its Tier column, and `<models of that tier or higher>` come from "Model tiers" (or the README
`Models:` line). The `navigate` step takes `wave-auto/navigator.md` and `start <start> · skip <units, or none>` for
`<skill>` and `<arguments>` and replaces the last three lines with
`Read <skills folder>/wave-auto/navigator.md and follow it with: start <start> · skip <units, or none>`.
The `navigate` and `status` steps only read: their prompts have no `Git writes:` line.
The `triage-answers` step appends `Answers:` and the user's answer verbatim. Model: the tier's model choice.
Launch every step with a fresh context and its tier's model, as the row of this vendor in `wave-plan/layout.md`,
"Vendors", says (Codex: `fork_turns: "none"`, `model: <model ID>`), and wait for its result as that row says.

`<unit>`: a plan folder; for an index part not planned yet, the folder its plan will have
(`plans/<date>-<topic>/plan-<K>`); before the index has parts, the index path; for `triage-ask` of a list start, which
has no index yet, `list`; for `navigate`, the start.

## Start phase

The only questions of a run. Each kind is asked at most once, all questions of one kind in one message, in the user's
language.

1. Read the clock with a shell command before writing anything, then write the `Started:` line with that time
   (`wave-plan/layout.md`, "Run times"); resolve the skills folder, the main checkout (`git rev-parse --show-toplevel`)
   and `<main branch>`; check the capabilities.
2. List start: run `triage-ask`; its index path gives `<topic>`. Right after its progress line, in the same text and
   before anything else, write the line `Resume: /wave-auto <index path> · $wave-auto <index path>`, whether or not
   questions follow (`questions 0` too).
3. Take the coordinator claim, the ref `refs/wave-method/claims/auto/<name>` (`wave-plan/layout.md`, "Coordinated
   runs", "Coordinator claim"): `<name>` is the index topic, or the plan slug for a plan start (the folder
   `plans/<date>-<topic>/plan-<K>` has slug `<topic>-p<K>`, the folder `plans/<date>-<slug>` has slug `<slug>`; no file
   is read for it); `<start>` in the holder line is the index path for a list start. Refused → ask whether the holder
   is gone (quote its holder line); yes → take it over; no → stop `wave-running`, naming the holder.
4. Questions: after `triage-ask` with `questions <n>` > 0, or when the navigator returns `next: ask <index>`, read the
   `- Q<n> · …` lines of "Open questions" with `git show triage/<topic>:<index path>`, ask them all in one message, as
   the text of your answer, and wait (end the turn). In Codex never use `request_user_input_async` or another input tool
   for them: in `codex exec` it only sleeps. With `questions 0`, or when the index has no `- Q<n>` line, ask nothing and
   do not wait. Then run `triage-answers` with the answer verbatim (`Answers: none` for 0 questions; the user may answer
   only some).
   When the navigator returns `next: ask-flow <plan folder> <branch>; …`: ask the flow question ("Flow question") once
   for every plan of that line, as the text of your answer, and wait (end the turn). One answer covers every plan of
   the line. A plain yes, in any language → one `flow` step per plan of the line, in its order, each with its progress
   line, then navigate. Any other answer → halt every plan of the line `manual-flow` ("Stops"), then navigate.
5. The start phase ends with the first step that is not `triage-ask`, `navigate` or a `flow` step of the answer to
   the flow question. From then on a navigator line `next: ask …` halts its unit, and a line `next: ask-flow …` halts
   every plan it lists, instead (`questions-late`, `next:` the manual command).

### Flow question

Asked in start phase 4, once, in the user's language: translate the template below, keep plan folders, branch names
and commands verbatim, and add or leave out nothing. One `- <plan folder> → <branch>` line per entry of the navigator
line, in its order. `<main branch>` is the one resolved in start phase 1. Every entry of an index start names the same
branch; if entries name different branches, write the paragraph once per branch, with its plans, in the same message.

```
These plans are in manual flow:
- <plan folder> → <branch>
They were planned without `flow autonomous`, so every ready feature waits for your review and is merged into
<main branch> only after you approve it. Switched to autonomous flow, this run approves a ready feature itself when
its tasks are done, its check is green and no problem concerns it, and merges it into <branch>, never into
<main branch>. Afterwards you review <branch> as one diff (`git diff <main branch>...<branch>`) and merge it into
<main branch> yourself (`git merge --no-ff <branch>` in the main checkout).
Switch all of them to autonomous flow? yes — switch them all · no — keep them manual: this run skips them and goes on
with the rest; one plan can be switched later with `/wave-run <plan folder> flow autonomous` · `$wave-run <plan folder> flow autonomous`.
```

Never write a step name (`flow`, `ask-flow`, `navigate`), a placeholder such as `integration/…` or a reason of your
own, and write no sentence before or after the question.

## Loop

```
repeat:
  rails (below) → end the run when one is reached
  navigate (start, skip = halted units), then its progress line
  add every `halt` line's unit to the halted units, keep its line for the report
  `done` → final report
  the same `next:` line as the previous navigate → halt that unit `no-progress`
  dispatch the `next:` line (table below), each step with its progress line as it returns
```

| Navigator line | Dispatch |
|---|---|
| `next: ask <index path>` | start phase only: the questions of 4 of the start phase, then `triage-answers` |
| `next: triage-cluster <index path> <cluster> …` | one `triage-cluster` step per cluster, in parallel up to the parallel limit, then `triage-finish` |
| `next: triage-finish <index path>` | `triage-finish` |
| `next: plan <index path> part <K>` | `plan` |
| `next: ask-flow <plan folder> <branch>; …` | start phase only: 4 of the start phase (the flow question, then one `flow` step per plan or one `manual-flow` halt per plan); later `questions-late` for every plan of the line |
| `next: wave <plan folder> <N>` | "Wave" below |
| `next: tasks <plan folder> <N> <ID>:<tier>[ needs <Needs>]; …` | "Wave" below, from its task steps |
| `next: re-plan <plan folder>` | `re-plan` |

After `triage-answers`, run the cluster steps its return names (none → `triage-finish`) without navigating first.

### Progress lines

Every step except `status`, whose report is the final one, gets its own line: `triage-ask`, `triage-answers`,
`triage-cluster`, `triage-finish`, `plan`, `re-plan`, `flow`, `wave`, `task` and `navigate` alike. For `navigate` the
result is its `next:` or `done` line.

- When a step returns, read the clock with a shell command (`date +%H:%M`; PowerShell `Get-Date -Format HH:mm`), then
  write its line to the user as text, before the next step starts. Never collect lines to write later: the "Steps"
  table of the final report does not replace them.
- Never estimate a time and never write a placeholder such as `17:3x`. The "Steps" table repeats the times of these
  lines.
- Steps launched together (tasks, clusters) get one line each, as each one returns.

## Wave

`wave` step → while it returns `waiting …`, for the tasks it lists:

1. Launch one `task` step for every listed task that can run here as a subagent of its tier (its `Needs` tools are in
   this session), in parallel up to the parallel limit, each on its tier's model: all of them at once when the limit
   allows (in Claude Code in one message), otherwise the next as one returns. Wait until every one of them has
   returned.
2. Only then: each listed task that cannot run here goes to "Session fallback". Once any task has returned a stop
   that ends the run ("Results of steps"), start no further one.
3. A task of 1 or 2 returned a stop that ends the run (`git-read-only` among them, "Results of steps") → end the run
   with the first such stop, whatever the other tasks returned. Else no task of 1 returned a stop (`tier-mismatch`,
   `capability-missing`, …) and no task of 2 was halted → the `wave` step again (the resume). Otherwise halt the unit
   with the first such stop or halt. Without a resume the commits of the other tasks stay on their branches, and the
   next `/wave-auto <start>` · `$wave-auto <start>` resumes the wave, where they return `already committed`.

A task ID run 3 times in one dispatch (once and two fix requests) and listed again → halt the unit `step-failed`.

A halt of one unit never ends the run and prints no `Stop` line: the unit goes to "Halts", and the loop navigates
again with that unit skipped ("Loop").

When the navigator line is `next: tasks …`, the wave is already waiting: start from the `task` steps of that line.

## Results of steps

A return line that does not match its step's form (or no return) → run the step once more; again wrong → halt the
unit `step-failed: <step>`. A `Stop <code>` return halts its unit with that line, except `target-unsafe`,
`target-conflict`, `target-unmerged` (one index shares one target) and `git-read-only` (every unit writes one
repository), which halt every unit of the run and end it.
A `triage-*` stop ends the run (nothing else can run before the index exists).

## Session fallback

A step that cannot run as a subagent of its tier (no subagents, no model choice for its tier, or a `Needs` tool
missing): when the environment can start a session with a model of that tier whose result comes back here, start it
there with the skill's command in its normal form, `flow autonomous` included
(`/wave-plan flow autonomous <index path> part <K>`, `/wave-run <plan folder> <N>`,
`/wave-run <plan folder> <N> task <ID>`), in the repository, and wait for its result. The session runs the skill
normally, so a whole wave in a session uses its own subagents. Then go on: for a task, with item 3 of "Wave"; for any
other step, navigate again. The session's text is not kept.

Otherwise halt the unit `tier-missing` or `capability-missing`, `next:` that command in both forms, "in a fresh
session with <models>", then `/wave-auto <start>` · `$wave-auto <start>` again.

## Rails

Checked before every step except `navigate` and `status`:

- `until`: no step starts at or after that time, read from the clock;
- `steps`: at most N steps; default 60. The count is the number of step subagents this run has launched for steps
  other than `navigate` and `status`: each agent call whose prompt has the line `Coordinated run · step <step> · …`.
  Count them again in this conversation before each step; never carry the count in mind.

Reaching one ends the run with its final report, `ended by rail: …`. A step already running is not cut short. A wave
left waiting by a rail stays 🔄 with its claim marked waiting: the next `/wave-auto <start>` · `$wave-auto <start>`
resumes it.

## End of the run

Release the claim, then run the `status` step (the start's plan folder for a plan start, no argument otherwise), so
that its report does not list this run's own claim. Read the clock and print:

```
## wave-auto · <start>
Run: <n> steps · ended by <done | rail: until <time> | rail: steps <N> | stop <code>> · <the capabilities line without "Capabilities: ">

### Steps

| Time | Step | Unit | Result |
|---|---|---|---|
| <HH:MM> | <step> | <unit> | <return line> |

### Halts

- <unit> — <reason> — next: <command or action>   (or "none")

### Status

<the status step's report, verbatim>

### Next

- Continue: `/wave-auto <start>` · `$wave-auto <start>` (only when a unit is halted, waiting or a rail ended the run)

Started: <…> · Finished: <…> (<duration>)
```

The Steps table has one row per step this run launched other than `navigate` and `status`, in the order launched;
`<n>` in `Run:` is the number of its rows, counted after the table is written, never from memory. Halts lists the
`halt` lines the navigator returned and the units halted by "Results of steps".
When no step ran, `### Steps` holds the one line `none` instead of the table and `### Status` the one line
`not run: no step ran`; every other part is written as the template shows.

`<start>` in the title and in `Continue:` is the start as typed: for a list start the index path once `triage-ask`
returned one, else the list verbatim; never a summary, a title of its own or a placeholder such as
`<original list>`. The Result cell is the step's return line, verbatim. Every Halts line ends with
`— next: <command or action>`.

The final report is this template and nothing else: no paragraph, section or note is added between or inside its
parts, the `status` report is copied verbatim, and nothing follows the `Started: … · Finished: …` line. The one
exception: the permission block of a `git-read-only` stop, printed right after the stop line. `### Next`
holds only the `Continue:` line, or `- none` when nothing is halted, waiting or cut by a rail. After the `status` step
returns, the only command the coordinator runs reads the clock.

## Stops

Every stop prints `Stop <code>: <one line> — next: <command or action>` as the first line of the report after the
`Started:` line. A stop that ends the run releases the claim, then prints the report of "End of the run", without the
`status` step when no step ran.

For `git-read-only` the stop line, in Codex the permission block, and the report are printed word for word as
"Stop `git-read-only`" below writes them.

Stops that end the run:

| Code | When | Next |
|---|---|---|
| `no-start` | the command has no `<start>` | `/wave-auto <list>`<br>`$wave-auto <list>`<br>`/wave-auto plans/<date>-<topic>/index.md`<br>`$wave-auto plans/<date>-<topic>/index.md`<br>`/wave-auto <plan folder>`<br>`$wave-auto <plan folder>` |
| `no-subagents` | the session has neither subagents nor a way to start a session | `/wave-triage <list>`<br>`$wave-triage <list>`<br>`/wave-plan <index path> part <K>`<br>`$wave-plan <index path> part <K>`<br>`/wave-run <plan folder> <N>`<br>`$wave-run <plan folder> <N>` |
| `git-read-only` | the session's git writes are `none` ("Capabilities"), an escalated write of the coordinator is refused too, or a step returns it | in Codex add the permission block, open a new Codex chat, then `/wave-auto <start>`<br>`$wave-auto <start>`; elsewhere allow git and file writes, then the same command |
| `wave-running` | the coordinator claim is refused and the user said the holder is not gone | wait for the holder, or release `refs/wave-method/claims/auto/<name>` once sure no `wave-auto` session runs, then `/wave-auto <start>`<br>`$wave-auto <start>` |
| `target-unsafe`, `target-conflict`, `target-unmerged`, any `triage-*` stop | passed through from a step ("Results of steps") | the `next:` of the step's own stop line |

Halts of one unit. A halt is not a stop: it prints no `Stop` line and does not end the run, whatever its code; the
run goes on with the other units and ends with them in "Halts":

| Code | When | Next |
|---|---|---|
| `questions-late` | the navigator returns `next: ask …` or `next: ask-flow …` after the start phase; one halt per plan of an `ask-flow` line | the manual command of the unit, for example `/wave-triage flow autonomous answers <index path>`<br>`$wave-triage flow autonomous answers <index path>`; for a plan in manual flow `/wave-run <plan folder> flow autonomous`<br>`$wave-run <plan folder> flow autonomous`, then `/wave-auto <start>`<br>`$wave-auto <start>` |
| `manual-flow` | the answer to the flow question is not a plain yes; one halt per plan of the line, reason `manual-flow: kept in manual flow by the user's answer` | `/wave-run <plan folder> flow autonomous`<br>`$wave-run <plan folder> flow autonomous`, then `/wave-auto <start>`<br>`$wave-auto <start>` |
| `no-progress` | the navigator returns the same `next:` line twice in a row | `/wave-status <unit>`<br>`$wave-status <unit>` |
| `step-failed` | a step's return does not match its form twice, or a task ID is listed again after three runs in one dispatch | `/wave-status <unit>`<br>`$wave-status <unit>` |
| `tier-missing` | a step needs a model of a tier this session cannot choose and no session can be started for it | its command in both forms ("Session fallback"), in a fresh session with the models of that tier, then `/wave-auto <start>`<br>`$wave-auto <start>` |
| `capability-missing` | a task's `Needs` names a tool this session lacks and no session can be started | the task's command in both forms ("Session fallback"), then `/wave-auto <start>`<br>`$wave-auto <start>` |
| any other `Stop <code>` of a step (`tier-mismatch`, …) | returned by a step ("Results of steps") | the `next:` of the step's own stop line |

### Stop `git-read-only`

Print this stop's line, in Codex its permission block, and its report exactly as written here, in English, whatever
the user's language: copy each line character by character and replace only each `<…>`. Translate, reword, shorten,
merge or add nothing; keep every line, blank line and fence. The values:

- `<repository>`: the main checkout of start phase 1; on Windows with backslashes, as Codex states its writable root.
- `<parent>`: the folder that holds `<repository>`. `<home>`: `CODEX_HOME`, else `.codex` in the user's home folder.
- `<refused path>`: `<repository>/.git` (on Windows `<repository>\.git`) when no step ran; otherwise the path of the
  refused write, or the path in the stop line a step returned.
- `<start>`: the start as typed ("End of the run").
- On Windows every `/` of a path in the block becomes `\` as well: `<repository>\.codex\config.toml`,
  `'<repository>\.codex'`, `<home>\config.toml`, `<repository>\.git\info\exclude`, as in the example below.

The stop line in Codex:

```
Stop git-read-only: <refused path> — next: add the permissions below and open a new Codex chat, then /wave-auto <start> · $wave-auto <start>
```

Elsewhere:

```
Stop git-read-only: <refused path> — next: allow git and file writes in the repository and in ../<repo-folder>.worktrees/, then /wave-auto <start> · $wave-auto <start>
```

In Codex a blank line and this permission block follow the stop line, with `$wave-auto <start>` for `<command>`
(the same block as `wave-plan/layout.md`, "Vendors", "Permissions in Codex"):

````
Permissions for Codex. This chat keeps its old ones: a change applies only to a new chat.

1. `<repository>/.codex/config.toml` — create it, or add to it, with `default_permissions` above its first `[…]` line:

```toml
default_permissions = "wave"

[permissions.wave]
filesystem = { ":root" = "read", '<parent>' = "write", ":tmpdir" = "write", '<repository>/.codex' = "read" }
```

2. `<home>/config.toml` — add this, unless it already has this entry (a second one breaks the file):

```toml
[projects.'<repository>']
trust_level = "trusted"
```

3. Add `.codex/` to `<repository>/.git/info/exclude`, then open a new Codex chat in this project and run `<command>`.
````

Then a blank line and the report of "End of the run". Example: a Codex run in `D:\work\textkit` with the start
`Add textkit/count.py with count_words(text).` whose git writes are `none`. Its first message is:

```
Started: 2026-11-28 02:19
Capabilities: subagents · parallel 3 · model choice (low gpt-6-luna, medium gpt-6.2-sol, high gpt-6.2-astra) · session start no · git writes none
```

and its final message, the last one of the run, is:

`````
Stop git-read-only: D:\work\textkit\.git — next: add the permissions below and open a new Codex chat, then /wave-auto Add textkit/count.py with count_words(text). · $wave-auto Add textkit/count.py with count_words(text).

Permissions for Codex. This chat keeps its old ones: a change applies only to a new chat.

1. `D:\work\textkit\.codex\config.toml` — create it, or add to it, with `default_permissions` above its first `[…]` line:

```toml
default_permissions = "wave"

[permissions.wave]
filesystem = { ":root" = "read", 'D:\work' = "write", ":tmpdir" = "write", 'D:\work\textkit\.codex' = "read" }
```

2. `C:\Users\me\.codex\config.toml` — add this, unless it already has this entry (a second one breaks the file):

```toml
[projects.'D:\work\textkit']
trust_level = "trusted"
```

3. Add `.codex/` to `D:\work\textkit\.git\info\exclude`, then open a new Codex chat in this project and run `$wave-auto Add textkit/count.py with count_words(text).`.

## wave-auto · Add textkit/count.py with count_words(text).
Run: 0 steps · ended by stop git-read-only · subagents · parallel 3 · model choice (low gpt-6-luna, medium gpt-6.2-sol, high gpt-6.2-astra) · session start no · git writes none

### Steps

none

### Halts

- none

### Status

not run: no step ran

### Next

- none

Started: 2026-11-28 02:19 · Finished: 2026-11-28 02:20 (1 min)
`````

## Resume

The same command in a new session: the start phase takes the claim (the old session released it, or the user confirms
the takeover), and the navigator finds where the state is. A list start resumes with
`/wave-auto plans/<date>-<topic>/index.md` · `$wave-auto plans/<date>-<topic>/index.md`; the coordinator writes it as
the `Resume:` line right after the progress line of `triage-ask` ("Start phase", 2).
