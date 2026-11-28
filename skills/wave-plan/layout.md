# Plan folders, files, names and statuses

Single source of truth for the wave skills: layout, reading rules, model tiers and the tier gate, names, status rules
and Markdown rules are changed here only — in this file and the `layout-*.md` files beside it.

## Files of this reference

A skill file names a section as `layout.md`, "<section>"; this table says which file holds it. A section named in
quotes inside these files is found the same way.

| File | Sections |
|---|---|
| `layout.md` | Files of this reference · Who reads what · Language · Run times · Skill paths · Version · Names · Commands |
| `layout-plans.md` | Folders · Files of a plan folder · Statuses · Running waves · Problem log · Re-plan escalation · Markdown rules · Archive |
| `layout-agents.md` | Model tiers · Tier gate · Lookup line · Environment capabilities · Parallel limit · Vendors |
| `layout-codex.md` | Git writes in Codex · Permissions in Codex · Trust · Stop `git-read-only` |
| `layout-flow.md` | Main readiness · Feature review · Flow · Auto-approval · Results of an autonomous run · Decision table |
| `layout-integration.md` | Integration target · Target claim · Wait · Take over · Planning in autonomous flow · Assumed readings · Chained parts and the integration branch |
| `layout-all-features.md` | All-features branch · All-features sync |
| `layout-coordinated.md` | Coordinated runs · Steps · Coordinator claim |

**Read every skill file whole**, each in a tool call of its own that prints that file and nothing else: never by a search,
a line range or the headings only, never two skill files in one tool call, and never a skill file together with the
output of another command. A script that runs several commands is one tool call. Codex cuts a long output in the middle,
and a rule you did not receive still binds you; when an output says it was cut, read the missing lines before you go on.
Read the files your row of "Who reads what" lists before you act, and any other file before the first step that needs a
section of it.

## Who reads what
Read only what the table lists. A file that does not exist means there is nothing of that kind yet.

| Reader | Reads |
|---|---|
| `wave-run` coordinator | `README.md`, `waves/w<NN>.md` of its wave, `problems.md`, `reviews/<feature>.md` of the features with a task in its wave or `👀 review`; a solution file only to resolve a conflict or a failure; `wave-run/task-mode.md` and `wave-run/merge.md` only when its step 1 says so; `wave-run/autonomous.md` only when the plan's flow is autonomous or the arguments are `flow …` ("Flow"); `wave-run/report.md` right before every final report |
| task subagent | its prompt, the solution files (and sections) the prompt names |
| task-mode session | `README.md`, its wave file, the solution files its prompt names; `wave-run/task-mode.md` |
| `wave-plan`, new plan | the index (`index.md`; for a large index also the `triage/P<n>.md` records of its part's problems), `wave-plan/templates.md` when writing files; the README of part J of the index when the part is marked "plan after part J is merged"; in autonomous flow of planning use the README source in "Chained parts and the integration branch" and also read `wave-run/autonomous.md`, "Integration target" |
| `wave-plan`, re-plan | `README.md`, `problems.md`, solution files of the affected P, the wave files where the open entries were found, every wave file not run yet that has a task of an affected feature |
| `wave-triage` coordinator | its `index.md`; the `triage/P<n>.md` records only of problems it re-judges or whose dependency candidates it confirms |
| triage subagent | its prompt; it writes only its assigned `triage/P<n>.md` records |
| `wave-status` | see its skill (READMEs, problem headers, Execution of 🔄/❌/⚠️ waves, review briefs of `👀 review` features and, in autonomous flow, of features merged into the integration branch but not yet into `<main branch>`, index "Parts") |
| `wave-auto` coordinator | `wave-auto/SKILL.md`; of `plans/` only the "Open questions" section of an index on its triage branch, when it asks them; everything else reaches it as return lines ("Coordinated runs") |
| navigator subagent | `wave-auto/navigator.md` and the git state it names; it changes nothing |
| coordinated step subagent | what the row of its skill says; its prompt names the skill and arguments ("Coordinated runs") |
| nobody | `CHANGELOG.md`; `wave-plan/scripts/` (skills run the script, they do not read it) |

Files of this reference each reader reads besides `layout.md` (a task subagent, a triage subagent and the navigator
read none of them; a coordinated step subagent reads its skill's row):

| Reader | Always | Only when |
|---|---|---|
| `wave-run` coordinator | `layout-plans.md`, `layout-agents.md`, `layout-flow.md` | autonomous flow or the flow form: `layout-integration.md`, `layout-all-features.md`; a coordinated run: `layout-coordinated.md`; Codex: `layout-codex.md` |
| task-mode session | `layout-agents.md` | a coordinated run: `layout-coordinated.md`; Codex: `layout-codex.md` |
| `wave-plan` | `layout-plans.md`, `layout-agents.md`, `layout-flow.md` | autonomous flow of planning: `layout-integration.md`, `layout-all-features.md`; a coordinated run: `layout-coordinated.md`; Codex: `layout-codex.md` |
| `wave-triage` coordinator | `layout-plans.md`, `layout-agents.md`, `layout-flow.md` | autonomous flow of planning: `layout-integration.md`, `layout-all-features.md`; a coordinated run: `layout-coordinated.md`; Codex: `layout-codex.md` |
| `wave-status` | `layout-plans.md`, `layout-flow.md`, `layout-integration.md`, `layout-all-features.md` | — |
| `wave-auto` coordinator | `layout-agents.md`, `layout-flow.md`, `layout-integration.md`, `layout-coordinated.md` | Codex: `layout-codex.md` |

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

Every run of a wave skill (`wave-triage`, `wave-plan`, `wave-run`, `wave-status`, `wave-auto`, including a task-mode session and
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
  (`triaged <start> – <end>`). `wave-status` writes nothing. `wave-auto` writes nothing of its own; its steps record
  their times.

## Skill paths
Paths of skill files (`wave-plan/layout.md`, `wave-run/task-mode.md`, `wave-plan/scripts/...`) are relative to the wave skills folder: the folder that holds `wave-triage/`, `wave-plan/`, `wave-run/`, `wave-status/` and `wave-auto/`, which is the parent of the loaded skill's own folder (`.claude/skills/` or `.agents/skills/` for a project install, the plugin's `skills/` for a plugin install). It is not the repository root. Resolve it once from the skill's base directory and use absolute paths when running a script from another folder.

## Version
The skill files carry no version number. A release is a git tag `vMAJOR.MINOR.PATCH` of the wave-method repository; `wave-plan/CHANGELOG.md` (agents do not read it) lists what each release changed.

## Names

- `<main branch>` — the repository's main branch (`master` or `main`), in every flow.
- `<main>` — where approved features are merged: `<main branch>` in manual flow, the plan's integration branch in
  autonomous flow ("Flow"). `wave-run` and `wave-status` resolve it by the flow, `wave-plan` by its
  flow of planning ("Planning in autonomous flow"); `wave-triage` always uses `<main branch>`.
- `<main checkout>` — the checkout where those merges are made: the repository's main checkout in manual flow, the
  integration worktree in autonomous flow.
- `<name>` — the name of the plan's integration branch after `integration/`: from `target:` of the README `Flow:`
  line; else, for a plan of an index part (README header line `- Index: plans/<date>-<topic>/index.md part <K>`,
  the path in backticks or not), the index `<topic>`, the index folder name without its `YYYY-MM-DD-` prefix; else
  `<plan>` ("Flow"). Used in autonomous flow only. `all-features` is never a `<name>`: `integration/all-features`
  gathers every integration branch ("All-features branch").
- `<plan>` — the plan slug from the README header (`slug: …`).
- `<plan folder>` — the plan folder's path relative to the repository root (`plans/2026-11-02-hop-tuning`).
- `<feature>` — `<feature-id>-<feature-slug>` from the "Features" table (e.g. `F1-cheap-interbody-omega`).
- `<task>` — `<task-id>-<task-slug>` from the "Tasks" table (e.g. `D-signed-speed-readouts`).

| What | Branch | Worktree (outside the repository) |
|---|---|---|
| tracking | `plan/<plan>` | `../<repo-folder>.worktrees/<plan>-plan` |
| feature | `feat/<plan>/<feature>` | `../<repo-folder>.worktrees/<plan>-<feature-id>` |
| task | `task/<plan>/<feature-id>-w<N>-<task>` | `../<repo-folder>.worktrees/<plan>-w<N>-<task-id>` — only when another task of the same feature runs at the same time (`wave-run` step 4) |
| integration (autonomous flow) | `integration/<name>` | `../<repo-folder>.worktrees/integration-<name>` |
| all features (autonomous flow) | `integration/all-features` | `../<repo-folder>.worktrees/integration-all-features` |

Example: plan `interbody-periapsis`, feature F1, wave 2, task D → `feat/interbody-periapsis/F1-cheap-interbody-omega`, `task/interbody-periapsis/F1-w2-D-signed-speed-readouts`.

## Commands

Every command a skill gives the user is printed in both forms, Claude Code first:
`/wave-run <args>` · `$wave-run <args>`. In a table cell both forms are separated by `<br>`. The arguments
are identical; only the first character differs.
