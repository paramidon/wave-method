# Wave skill set changelog

Releases are git tags `vMAJOR.MINOR.PATCH`; the release workflow copies the tag into `.claude-plugin/plugin.json`,
and no other file carries a version. Changes since the last tag go into a line
`- Unreleased — …` at the top; a release renames it to the tag and date.

- v3.0.1 (2026-12-05) — the first published release of v3: the release run of v3.0.0 failed, so v3.0.0 has no GitHub
  release and no plugin update. The release workflow runs on Ubuntu 24.04: `ubuntu-latest` became Ubuntu 26.04, whose
  default `timeout` comes from uutils, and the night driver accepts only GNU `timeout`. README "Night runs on Linux"
  says to install `coreutils-from-gnu` on Ubuntu 26.04.
- v3.0.0 (2026-12-05) — breaking. The skills go back to v2.12.0. Removed: `wave-auto` with its
  navigator; autonomous flow with `wave-run/autonomous.md`, integration branches, `integration/all-features` and
  claim refs; the flow switch and re-plan escalation; the coordinated phases of `wave-triage`; the Codex permission
  profile and model lookup; the split of `layout.md` into `layout-*.md` with `test_layout.py`; example 03 and the
  rehearsal docs under `docs/rehearsals/`. Why: since v2.13.0 the skills had grown too complex to follow, and
  `wave-auto` still did not finish a night unattended. Kept from v2.13.0–v2.15.0: a task adds its own files by name
  and never commits generated files; `wave-run` checks every commit of a task for out-of-scope paths and never cleans
  them up with a new commit; `Wave-Model` sits in one trailer block with any other trailer, and the tier gate reads it
  with git; a wave file's `Merged` time comes from the merge commit; `status_check.py` reports a `Merged` hash on a
  feature that is not ✅ merged (`merged-fields`); every skill launches at most the environment's parallel limit of
  subagents at once; the fixes to example 01; task commits and files without a byte order mark; the check of the
  commit subject `<plan> <feature-id> / <task-id>: `; the task-mode "Commit rules"; `wave-status` takes leftover
  worktrees only from `git worktree list`. A Codex session cannot name its model, so it runs only `low` tasks.
  `wave-triage` and `wave-plan` cut vertical slices: dependent work stays in one part and one feature, a foundation
  that several problems need gets its own first part, and the triage answer ends with a night schedule.
  For a script that runs waves at night: `wave-run <plan> <N> unattended [park <F-IDs>]` never asks, never merges and
  records every stop in git; a feature can be `⏸ parked` for the night, its tasks skipped and its entries raising no
  stop, until a re-plan by day moves its unfinished tasks to the end; `wave-plan <plan> replan F<k> unattended
  [max <N>]` re-plans one feature in appended waves only; `status_check.py` gains `--outcome`, `--gate` and
  `--replan`, which the script reads instead of the session's text.
  New `night/`: a Bash driver `night/run.sh` for a Linux host, started by a systemd timer or cron, runs the next wave
  of each plan in its queue in a fresh Claude Code session confined by bubblewrap and the sandbox rules of
  `night/permissions.json`, inside a night window, a time limit per call and a spending cap. It re-plans a failing
  feature once per night and parks it when it fails again or changes dependency or CI files; it never merges into
  `main`, pushes only the plans' tracking and feature branches, resumes after a reboot from its journal and git, and
  writes one morning report per night that starts with what needs the user. README "Night runs on Linux" covers the
  setup, the queue, the first night and the morning review; the release workflow runs the night tests. Not verified
  yet: the driver with the real Claude CLI, installed systemd units, and Linux outside WSL.
- v2.15.0 (2026-11-29) — Codex with approvals works again without the permission profile (a regression of v2.13.0): `wave-auto`
  no longer stops `git-read-only` before trying; a write the sandbox refuses is run again with escalated permissions,
  and Codex subagents get a `Git writes:` prompt line. `git-read-only` is left for a refused escalation or approval
  policy `never`, and in Codex prints the permission and trust lines filled in with the machine's paths. The profile in
  README and `layout.md` writes paths in single quotes: double-quoted Windows paths were not valid TOML.
  `wave-auto` prints the `git-read-only` stop line, the permission block and the report of a run with no step word for
  word from its own section "Stop `git-read-only`", with a filled example; the block is printed in English as written.
  Task subagents write commit messages and files without a byte order mark, and `wave-run` sends a task whose commit
  subject or new file starts with one back to its fix loop. `wave-status` takes leftover worktrees only from
  `git worktree list` and suggests `git worktree prune` for one whose folder is gone. `wave-run` sends a task whose
  commit subject does not start `<plan> <feature-id> / <task-id>: ` back to its fix loop, and the launch header and
  task mode say that `<plan>` is the plan's slug, not the project's name. A task-mode session reads its commit rules in
  `wave-run/task-mode.md`, "Commit rules", which `wave-run` tells it to read first and on its own. Before, they were
  only in the launch header in the middle of `wave-run/SKILL.md`, which a read cut by Codex's output limit never showed.
  The shared reference `wave-plan/layout.md` is split into files of at most 16000 bytes (`layout.md` says which file
  holds which section and who reads it), and every skill reads them whole, each in a tool call of its own that prints
  nothing else; a task-mode session is told which of them to read, and `wave-status` always reads the integration
  file: no Codex session of a rehearsal ever received all of the 69 KB file. Autonomous flow also gathers every
  integration branch into `integration/all-features`, which the user tests and merges into `main`; a new integration
  branch starts from it, so a new list sees work not yet in `main`; `wave-status` shows what is not gathered. A run that
  would create a new integration branch while `main` conflicts with the gathered work stops `target-conflict` and
  leaves no branch behind.
- v2.14.0 (2026-11-28) — the flow form `/wave-run <plan folder> flow autonomous` switches a plan of an index part to the
  index's shared `integration/<topic>` instead of `integration/<plan>` (`layout.md`, "Names"); `status_check.py`
  reports `flow-target` for an index part whose `target:` names another branch.
  `wave-auto` asks one fixed, plain question about every plan of its start that is in manual flow (the navigator's
  `next: ask-flow` line lists each plan with its integration branch): yes switches them all, any other answer halts
  them `manual-flow`, and a later manual plan no longer halts `questions-late`.
- v2.13.0 (2026-11-27) — a second flow, `autonomous`, next to the default `manual` one (`layout.md`, "Flow"). A
  README line
  `- Flow: autonomous · target: integration/<name> · manual review: <F-IDs>`
  lets `wave-run` approve a ready feature itself
  when all its tasks are done, its check is green after merging the target, no open entry concerns it, its commits pass
  the tier gate and it is not under manual review, and merge it into the integration branch `integration/<name>` instead
  of the main branch, which autonomous flow never changes. Every question of `wave-run` has a fixed answer (new
  `wave-run/autonomous.md`); the flow form `/wave-run <plan folder> flow <manual|autonomous> [review <F-IDs>]` switches
  it between waves. `wave-triage` and `wave-plan` take `flow autonomous` as their first words and record assumed
  readings instead of asking; the parts of an index share one integration branch, a later part is planned against it,
  and a claim ref `refs/wave-method/claims/integration/<name>` lets one run at a time write it. Reports and
  `wave-status` show the flow and every merged feature with its review block until the integration branch is merged.
  `status_check.py` checks the `Flow:` line (`flow-line`, `flow-review-unknown`); new example
  `examples/03-autonomous-night-run/`. Fixes from the end-to-end runs: a task adds its own files by name and never
  commits generated files; `wave-run` finds out-of-scope paths in every commit of a task, never cleans them up with a
  new commit, and auto-approval also needs a clean scope; `status_check.py` reports a Merged hash on a feature that is
  not ✅ merged (`merged-fields`); a task keeps `Wave-Model` in one trailer block with any other trailer, and the tier
  gate reads it with git; a `Merged` line of a wave file takes its time from the merge commit, not from the clock;
  example 01's CI workflow needs no file of another feature; example 01's README session is part of its P2 solution. A
  plan without a `Flow:` line behaves as before. Re-plan escalation (`layout.md`, "Re-plan escalation"): each README
  `Re-plans:` sub-item names the features it fixed from wave entries (`fixes:`); a feature's second re-plan is escalated
  — its assumption verified by running code and recorded as evidence, its new tasks `high`, and in autonomous flow its
  review manual — and a third is held until the user's `/wave-plan <plan folder> override F<k>: <direction>` (stop
  `replan-limit`); `wave-run` and `wave-status` show each feature's count, and `status_check.py` checks the record
  (`replan-fixes`, `replan-escalation`). New skill `wave-auto`: one command runs triage (its questions asked once, at
  the start), the plan of every part and every wave in autonomous flow inside one session, each step as a subagent that
  returns one line (`layout.md`, "Coordinated runs"; navigator rules in `wave-auto/navigator.md`); git is its only
  memory, so the same command in a new session continues; a claim ref `refs/wave-method/claims/auto/<name>` keeps one
  coordinator per start. `wave-triage` gains the phases `ask`, `answers`, `cluster` and `finish`; a task-mode session
  puts its report block into its last commit's body, does not redo a committed task and takes fix requests from the wave
  file; `wave-run` stops `manual-flow` in a coordinated run of a manual plan. Installers and the plugin list the fifth
  skill. Codex: the model tiers name GPT models with exact IDs (`gpt-6-luna`, `gpt-6.2-sol`, `gpt-6.2-astra`); a Codex
  agent, which cannot name its model, takes it from the rollout of its thread for the tier gate (`layout.md`, "Vendors",
  model lookup); `layout.md` "Vendors" says how each capability is reached in Claude Code and Codex, and every skill
  launches at most the environment's parallel limit of subagents at once; README shows the Codex plugin install; a
  rehearsal of `$wave-auto` in the Codex CLI up to the start of a wave. Codex permissions: a permission profile that
  writes only the folder holding the repository (`layout.md`, "Vendors"; README "Codex permissions"); a git write the
  sandbox refuses stops `git-read-only`; prompts to Codex subagents carry the model lookup right after the gate line.
  Codex applies a project's profile only in a trusted project: README "Codex permissions" and `layout.md` ("Permissions
  in Codex", "Trust") show the entry of `~/.codex/config.toml` that trusts it. README shows where to start an unattended
  run: the CLI or desktop app of Claude Code or Codex, interactive or from a script.
- v2.12.0 (2026-11-16) — the `wave-run` final report has a fixed template in the new `wave-run/report.md`, which the
  coordinator reads right before every report (a finished wave, a stop, a task-mode wait, a merge). The wave report
  now always shows a waves table next to the tasks and features tables, and keeps every section even when it has
  one row. The file says that the format is part of the user's request, so the environment's default answer style
  (short prose, no tables) does not shorten it, and a review block is never replaced by a link. The merge report
  follows the same file. Step 9 of `wave-run/SKILL.md` and the "Report" of `merge.md` now point to it.
- v2.11.0 (2026-11-09) — everything written to the repository is English, always, whatever language the user, the list or the
  existing project uses (`layout.md`, "Language"): each skill states the rule up front, the triage subagent prompt and
  the task header say it explicitly, and a non-English doc that a task changes is translated as a whole; only the
  user's verbatim words and product text the user asked for stay in another language. The chat stays in the user's
  language.
- v2.10.0 (2026-11-05) — a tier gate keeps tasks off weaker models (`layout.md`, "Tier gate"): every `medium` and `high` task
  prompt starts with `Required tier: …`; the executor names its own model first and, below the tier or unknown,
  stops `tier-mismatch` without touching anything (no one can waive it; only a re-plan lowers a task's complexity);
  task commits carry a `Wave-Model:` trailer and reports a `Model:` line; `wave-run` merges nothing whose commits
  lack the trailer or name a weaker model — the task becomes ⚠️ and runs again on its tier.
- v2.9.0 (2026-11-05) — every run of a wave skill shows its start and end time, read from the system clock (`layout.md`,
  "Run times"): the first line is `Started: <date time>`, the last line of the final report is
  `Started: … · Finished: … (<duration>)`; `wave-run` writes `Started` / `Finished` into the wave's Execution,
  `wave-plan` writes `planned <start> – <end>` into the README header (a re-plan into its `Re-plans:` item) and
  `wave-triage` writes `triaged <start> – <end>` into the index header.
- v2.8.0 (2026-11-04) — support for Google Antigravity and Gemini CLI is removed: no Antigravity plugin manifest, Gemini
  CLI extension or `commands/`; Gemini models are gone from the model tiers; the installers' Codex links option is
  `--no-codex` / `-NoCodex` again (`--no-agents` / `-NoAgents` no longer exist). A feature waiting for review is
  shown in a short review block (`layout.md`, "Feature review"), in `wave-run` and `/wave-status` alike: its
  essence and up to five feature-specific test steps with expected results, plus anything worth a look; no task
  list, check counts, diff statistics, review commands or build and launch steps. "How to try" lines and task
  `Try:` lines name only feature-specific actions.
- v2.7.0 (2026-11-04) — `/wave-status` shows each feature waiting for review with the same full brief as `wave-run`: what
  and why, what was done, how it was checked, how to test it, what is worth a look, commits and diff summary; for
  a plan run before v2.6.0 it builds the brief read-only from the README, the branch's commits and diff and the
  last wave's Execution.
- v2.6.0 (2026-11-04) — a finished feature is reported with what was done and how to test it, not only its title and
  branch: `wave-plan` writes a "How to try" line per feature (commands, actions, expected result); task reports add
  `Done:` and `Try:`; `wave-run` keeps each feature's review brief in `reviews/<feature>.md` on the tracking branch,
  wave by wave, adds numbered "How to test" steps, and prints the brief in full; `wave-status` and the `merge` form
  show the same brief.
- v2.5.0 (2026-11-03) — a re-plan that leaves a feature branch red no longer leaves earlier tasks of that feature
  with `Known failures: none`: it reads every wave file not run yet of the affected features, runs the tests on
  their branches, prefers fixing first, otherwise lists the red tests per branch in the README, the wave files and
  the prompts; `wave-run` does not count known failures from the wave file either, and stops `plan-defect` on an
  unlisted red test that an open entry names. Every search in a check names its paths, because the plan folder is
  on every branch.
- v2.4.0 (2026-11-01) — the skills also run in Google Antigravity and Gemini CLI: the repository installs as an
  Antigravity plugin (`plugin.json`) and a Gemini CLI extension (`gemini-extension.json`, `/wave-*` commands in
  `commands/`), the installers' `.agents/skills/` links serve Codex, Antigravity and Gemini CLI (`--no-agents` /
  `-NoAgents`, the old `--no-codex` still works), and the model tiers name Gemini models for every tier.
- v2.3.0 (2026-10-31) — `wave-run` offers each feature under review with a review brief: what the feature is and
  which user problems it solves (before → after), what each task did, how it was checked, and what is worth a look;
  the merge question names what the feature changes in one line.
- v2.2.0 (2026-10-31) — a feature waiting for the user's review is `👀 review` instead of the green `✅ ready`, so it no
  longer looks like a merged one (an old `✅ ready` reads as `👀 review`); the `wave-status` feature table gains a
  `Branch` column, and the `wave-run` report shows the branch in its feature table and a `Review branch:` line
  per feature under review.
- v2.1.0 (2026-10-31) — `wave-run` no longer merges features on its own: a finished feature becomes `✅ ready`
  (`Waiting for: review`) and is offered on its own branch with review commands; it is merged only when the user
  approves it (`merge F1` in the session, `/wave-run <plan> merge <F-IDs>`, or their own `git merge`); review
  findings become problem entries. `deferred-merges.md` is replaced by `merge.md`; a wave that needs another
  feature names `F<k> merged` in `Depends on:` and stops `feature-unmerged` until it is merged.
- v2.0.5 (2026-10-31) — `wave-status` leads with feature status (a count per status, a table with task progress and
  merge hash) before the wave line.
- v2.0.4 (2026-10-29) — the release workflow writes the tag's version into `version` of `.claude-plugin/plugin.json`
  on `main` and into the archives, so Claude Code shows the release version and offers the update.
- v2.0.3 (2026-10-29) — the changelog no longer lists the deleted tag v2.0.1.
- v2.0.2 (2026-10-29) — the version lives only in the release tag: version lines, `skills: vN` in plan and index
  headers, `SKILL_SET_VERSION` and the plugin `version` field are removed.
- v2.0.0 (2026-10-29) — skill file paths are relative to the wave skills folder instead of `.claude/skills/`, so the
  set also works as a Claude Code plugin.
- v1 (2026-10-29) — first public version (untagged).
