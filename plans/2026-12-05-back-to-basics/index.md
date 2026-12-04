# Back to basics — index

- Index: `plans/2026-12-05-back-to-basics/index.md` · created 2026-12-05 · base: f15fdae · triaged 2026-12-05 00:28 – 2026-12-05 00:55
- Source: `docs/lists/2026-12-05-back-to-basics.md` (the user's list, not tracked); its problem texts are quoted in the records below, the rest under "Context"

## Clusters

| Cluster | Area | Problems |
|---|---|---|
| skills | the wave skills under `skills/`, `status_check.py`, examples | P1, P2, P3, P4, P7 |
| night-driver | a new driver script outside the skills, its tests, the README | P5, P6, P8 |

## Problems

### P1. Roll the skills back to v2.12.0 and re-apply eleven later fixes

**User's words:**

> **P1. Roll the skills back to v2.12.0 and keep only a few later fixes.** Restore `skills/`, `examples/`, README,
> CONTRIBUTING, the installers and the plugin manifests to v2.12.0, then re-apply only these:
>
> - a task adds its own files by name and never commits generated files (v2.13.0);
> - `wave-run` checks every commit of a task for out-of-scope paths and never cleans them up with a new commit
>   (v2.13.0);
> - a task keeps `Wave-Model` in one trailer block with any other trailer, and the tier gate reads it with git
>   (v2.13.0);
> - a wave file's `Merged` line takes its time from the merge commit, not from the clock (v2.13.0);
> - `status_check.py` reports a Merged hash on a feature that is not ✅ merged (`merged-fields`) (v2.13.0);
> - every skill launches at most the environment's parallel limit of subagents at once (v2.13.0);
> - the fixes to example 01 from the end-to-end runs (v2.13.0);
> - task subagents write commit messages and files without a byte order mark, and `wave-run` sends a task whose commit
>   subject or new file starts with one back to its fix loop (v2.15.0);
> - `wave-run` sends a task whose commit subject does not start with `<plan> <feature-id> / <task-id>: ` back to its
>   fix loop, where `<plan>` is the plan's slug (v2.15.0);
> - the task-mode commit rules live in `wave-run/task-mode.md`, "Commit rules" (v2.15.0);
> - `wave-status` takes leftover worktrees only from `git worktree list` and suggests `git worktree prune` for one whose
>   folder is gone (v2.15.0).
>
> Everything else added in v2.13.0–v2.15.0 goes away:
>
> - `wave-auto` with its navigator, scripts and tests;
> - autonomous flow and `wave-run/autonomous.md`;
> - integration branches, `integration/all-features` and claim refs;
> - the flow switch and re-plan escalation;
> - the coordinated phases of `wave-triage`;
> - the Codex permission and model-lookup work;
> - the split of `layout.md` and `test_layout.py`;
> - example 03 and the rehearsal docs of removed features.
>
> Plans in `plans/archive/` stay as history. The changelog gets one entry that says what was removed and why. The next
> release is a major version.

**Clarifications:** Q1: delete the whole `docs/rehearsals/` folder (user's answer, 2026-12-05). Q2: remove the Codex model lookup and the exact GPT model IDs as listed; until the later item "Codex as a second executor", a Codex session cannot name its model and runs only `low` tasks (user's answer, 2026-12-05). Assumed: `skills/wave-plan/CHANGELOG.md` is not rolled back; it keeps every entry and gets one new entry for v3.0.0. Assumed: `.github/workflows/release.yml` drops its `test_layout.py` line.

**Where:** restore from `v2.12.0`: `skills/` (except `CHANGELOG.md`), `examples/`, `README.md`, `CONTRIBUTING.md`, `install.ps1`, `install.sh`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`; delete what v2.12.0 does not have: `skills/wave-auto/`, `skills/wave-run/autonomous.md`, `skills/wave-plan/layout-*.md`, `skills/wave-plan/scripts/test_layout.py`, `examples/03-autonomous-night-run/`, `docs/rehearsals/` (all 15 files); `.github/workflows/release.yml:41` (`test_layout.py` line). v2.12.0 itself mentions none of `wave-auto`, autonomous flow or integration branches (`git grep` at the tag is empty) · **Reuse:** the commits of the kept fixes, as the source of their wording (each written against the v2.13+ text, so re-expressed in v2.12.0's single `layout.md`, never cherry-picked whole): `c613639` (task adds its own files by name, scope checked in every commit; drop its `autonomous.md` part and the auto-approval scope condition), `47e212d` (one trailer block for `Wave-Model`), `4af0ada` (`Merged` time from the merge commit; `merge.md` part only), `d6d9de9` (`merged-fields` in `status_check.py` with its test), `5841ace` (parallel limit; `wave-run` and `wave-triage` parts only, not the Codex model choice), `00b0d31` and `64fdda7` (example 01), `a46eaf6` (byte order mark), `acff5a5` (commit subject with the plan slug), `b7a2d31` and `cd84d95` (task-mode "Commit rules"), `462903f` (`wave-status` worktrees from `git worktree list`)

**Likely cause:** v2.13.0–v2.15.0 added `wave-auto`, autonomous flow, integration branches, re-plan escalation and the Codex work on top of v2.12.0, mixed in the same commits with small fixes the user wants to keep; a plain checkout of the tag loses those fixes, a revert of the features is impractical across 208 commits. (unverified)

**Difficulty:** medium · **Size:** 4+ tasks (restore and delete, `wave-run` fixes, `status_check.py` with tests, `wave-status` and task mode, example 01, changelog), modules `skills/`, `examples/`, README, installers, plugin manifests

**Depends on:** none. P2, P3, P4, P7 and P8 change files this problem restores (`skills/wave-run/SKILL.md`, `skills/wave-plan/SKILL.md`, `skills/wave-triage/SKILL.md`, `skills/wave-plan/layout.md`, `status_check.py`, `README.md`)

### P2. Add an unattended form of `wave-run` that never asks: a fixed answer or a stop

**User's words:**

> **P2. `wave-run` runs a wave unattended.** The night script needs a form such as
> `/wave-run <plan folder> <N> unattended` that never asks me anything. Each question of v2.12.0 either gets a fixed
> answer or becomes a stop:
>
> - open problems of a feature that is not parked → stop `open-problems` (the script re-plans or parks before the wave,
>   so this means a bug in the script);
> - leftover task branches → stop `leftover-branches`;
> - a ready feature becomes `👀 review` and waits, with no merge and no question.
>
> The form never merges into `main` and never pushes. The script reads the outcome from git through `status_check.py`,
> not from the session's text.

**Clarifications:** Assumed: a task that needs task mode (no model of its tier for a subagent, or a tool from its `Needs`) cannot run unattended and becomes a stop, recorded in the wave file like every stop. Assumed: the outcome for the script is a machine-readable mode of `status_check.py` (wave status and stop code from the wave file's Execution, feature statuses with `Waiting for`, open entries per feature) in a line format (Q4: bash reads it without a JSON parser).

**Where:** (line numbers at v2.12.0; part 1 restores these files) `skills/wave-run/SKILL.md`: forms :18–27, Stops table :83–111, step 1 questions :145–149 (`leftover-branches`, `open-problems`), task mode :74–75, step 10 "Ask about each ready feature" :332; `skills/wave-run/merge.md` (not called unattended); `skills/wave-run/report.md`; `skills/wave-plan/scripts/status_check.py` `check()` :75, `main()` :132, and `test_status_check.py` · **Reuse:** the removed `skills/wave-run/autonomous.md` and the "Decision table" of `skills/wave-plan/layout-flow.md` (in git at `f15fdae`) list every question point of `wave-run` with a fixed answer; take the stops, leave out every merge

**Likely cause:** v2.12.0 asks the user at three points (leftover task branches, open entries, each ready feature) and reports only in the session's text; there is no form that never asks and no outcome a script can read from git. (unverified)

**Difficulty:** medium · **Size:** 2–3 tasks, modules `wave-run`, `status_check.py`

**Depends on:** P1 (same files: `wave-run/SKILL.md`, `status_check.py`); P3 (the form takes `park <F-IDs>`; same files `wave-run/SKILL.md`, `status_check.py`); needed by P5 (the script calls this form and reads its outcome)

### P3. Add the feature status `⏸ parked`: its tasks skipped, no stops, checked by code

**User's words:**

> **P3. Park a feature.**
>
> - A feature status `⏸ parked` with `Waiting for: morning — <problem IDs>`.
> - The unattended form takes `park <F-IDs>`, and the "wave N started" commit records those features as parked.
> - Their tasks in this wave and in later waves are skipped and marked `⏸`. Their open problems raise no stop.
> - `earlier-wave-open` no longer blocks when every task of the earlier wave that is not ✅, ⚠️ or ➖ belongs to a parked
>   feature. This check lives in `status_check.py`, with tests, not only in skill text.
> - By day, a re-plan of a parked feature moves all its unfinished tasks into new waves at the end of the plan and
>   clears `⏸`.
> - `wave-status` shows parked features with their reason.
> - Features that depend on a parked feature (`F<k> merged`) wait, as before.

**Clarifications:** Assumed: `⏸` is also a task status ("marked `⏸`"), and `status_check.py` learns the mark. Assumed: the `earlier-wave-open` rule moves into `status_check.py` as a check the skill and the script call before a wave; today it exists only as skill text.

**Where:** (line numbers at v2.12.0) `skills/wave-plan/layout.md` "Statuses" :157–175 (status sets, `Waiting for` values, status check rule); `skills/wave-plan/scripts/status_check.py` `MARK` :6, `tables()` :27, `check()` :75, `test_status_check.py`; `skills/wave-run/SKILL.md` stop `earlier-wave-open` :95 and its check :140, step 2 "wave started" commit :157–165, launch in step 4 :180; `skills/wave-plan/SKILL.md` "Re-planning" :56–72 (move a parked feature's unfinished tasks to new waves at the end, clear `⏸`); `skills/wave-status/SKILL.md`; `skills/wave-plan/templates.md` · **Reuse:** the existing `Waiting for` cell and the ➖ handling of `status_check.py` as the pattern for a status that is not a problem

**Likely cause:** the status sets have no state for "stopped for tonight, not broken": a ⚠️ feature raises `open-problems`, and an earlier wave with a ⚠️ task of one feature blocks every later wave (`earlier-wave-open`), so one failing feature stops the whole plan. (unverified)

**Difficulty:** medium · **Size:** 4+ tasks, modules `layout.md`, `status_check.py` with tests, `wave-run`, `wave-plan` re-plan, `wave-status`

**Depends on:** P1 (same files); P2 (same files `wave-run/SKILL.md`, `status_check.py`; P2's form takes the parked list); P4 (same section "Re-planning" of `wave-plan/SKILL.md`, same `status_check.py`); needed by P5 (the script parks features through the form) and P6 (the report lists parked features)

### P4. Add an unattended re-plan of one feature with limits checked by code

**User's words:**

> **P4. Re-plan one feature unattended.** The night script needs a form such as
> `/wave-plan <plan folder> replan F<k> unattended` that plans fixes only for the open problems of that feature. The
> re-plan:
>
> - never asks, but records an assumed reading or stops;
> - changes no other feature;
> - adds no new dependency, package, system tool or test engine;
> - adds at most 3 tasks (a setting).
>
> A re-plan that would break a limit stops, and the script parks the feature. The limits are checked by code after the
> re-plan (the script or `status_check.py`), not left to the model.

**Clarifications:** Q3: the plan check covers the task count, other features untouched and waves appended at the end; dependencies are guarded at run time: the night permissions deny package managers, and after each wave the script (P5) checks that the feature branch changes no dependency or CI file (user's answer, 2026-12-05). Assumed: the task limit (default 3) comes from the script's config and is passed to the check as an argument.

**Where:** (line numbers at v2.12.0) `skills/wave-plan/SKILL.md` "Input" :19–35 (forms), "Re-planning" :56–72, step 8 self-check :189–206 (status check at a re-plan); `skills/wave-plan/scripts/status_check.py` (a new check that compares the plan folder at a base commit with the re-planned one: new task rows only for F<k>, at most N, only in new waves; no row, wave file or solution of another feature changed) and `test_status_check.py` · **Reuse:** the existing re-plan procedure (new solutions, new waves after the last one, `→ task` marks, `Re-plans:` header item); P3's re-plan of a parked feature

**Likely cause:** a re-plan asks the user when something is unclear and may change any part of the plan; nothing bounds its size (the night re-plan grew plan 2 to 21 tasks in 9 waves) and no code checks the result. (unverified)

**Difficulty:** medium · **Size:** 2–3 tasks, modules `wave-plan`, `status_check.py`

**Depends on:** P1 (same files); P3 (same section "Re-planning" of `wave-plan/SKILL.md`, same `status_check.py`); needed by P5 (the script calls this form and runs its limit check)

### P5. Write the night driver: a short bash script with config, state, lock, push and tests

**User's words:**

> **P5. Night driver script.** A short shell script, started by a systemd timer or cron on a Linux machine such as a
> Raspberry Pi. It:
>
> - sets PATH itself from its config (for example, from the Node version manager's environment) and checks that
>   `claude`, `node`, `git` and the project's check command run before the first wave; if they do not, it ends at once
>   with a clear message;
> - runs `git fetch`, fast-forwards local `main` and the queued plans' branches to origin, and ends a plan for the night
>   if its branch has diverged;
> - works through a queue of plan folders, in order, from a file I edit by day;
> - runs each wave as `claude -p` in a fresh session, with the model from its config, a time limit per wave and limits
>   for the night (a time window and, if the CLI supports one, a budget);
> - after each wave, reads the result with `status_check.py`:
>   - a feature with new problems gets one unattended re-plan (P4) per night;
>   - a feature that fails again is parked (P3);
>   - a stop that needs me ends the plan for the night, and the script moves on to the next plan;
> - keeps its own state for the night (re-plan counts, parked features) in one file, so a restart after a reboot
>   continues from git and that file;
> - takes a lock, so two runs never overlap;
> - never merges into `main`, and at the end pushes the plans' tracking and feature branches (never `main`) so that I
>   can review from another machine;
> - runs `claude` with a permission setup that allows editing the repository, git and the project's checks, and denies
>   `sudo`, package managers, network installs and writes outside the repository (a NAS with other projects is mounted
>   on the Pi); never full access.
>
> Tests use a fake `claude` that plays out each outcome on a local bare repository: a green wave, a failing task, a
> re-plan that fixes it, a re-plan that does not, a stop and a timeout.

**Clarifications:** Q4: a new short bash script; it reads the outcome from `status_check.py` in a line format; tests in Python (`unittest`, as the repository's other tests) with a fake `claude`; pieces borrowed from the removed driver (user's answer, 2026-12-05). Q5: a top-level folder of this repository, run from a clone of wave-method on the Pi, passing the clone's skills to `claude` (`--plugin-dir`), so skills, `status_check.py` and script share one version (user's answer, 2026-12-05). Assumed: Linux only (bash, systemd timer or cron); tests skip where bash or `flock` is missing. Assumed: the night session may write the repository and its worktrees folder `../<repo-folder>.worktrees/`, which lies outside the repository; everything else, the NAS included, is denied. Assumed: the budget limit is `claude -p --max-budget-usd` (documented in the removed `docs/claude-print-mode.md`). Assumed: after each wave the script checks that a feature branch changes no dependency or CI file (Q3) and parks the feature if it does.

**Where:** new folder at the repository root (name chosen by the plan, e.g. `night/`): the script, an example config, an example queue file, systemd service and timer units, tests with a fake `claude`; `.github/workflows/release.yml` (run the new tests); calls `/wave-run <plan folder> <N> unattended [park <F-IDs>]` (P2, P3), `/wave-plan <plan folder> replan F<k> unattended` (P4) and `status_check.py` (P2–P4) · **Reuse:** the removed Python driver at `abfd0a5^`: `scripts/wavedriver/claude.py` (the `claude -p` call form, exit and usage-limit handling), `rails.py` (lock, deadline, limits), `gitstate.py` (reading plan state from git), `scripts/tests/fake_claude.py` and `test_fake_claude.py` (a fake CLI that plays scripted outcomes on a test repository), `docs/claude-print-mode.md` (verified flags: `--permission-mode`, `--setting-sources`, `--plugin-dir`, `--add-dir`, `--max-budget-usd`, `--output-format json`, stdin from `/dev/null`)

**Likely cause:** nothing in the repository runs waves unattended since the Python driver was removed; the night failures (no Node on the service's PATH, a stop read as done, nothing pushed) all come from the session deciding what the script should decide. Unverified: Claude Code permission rules limit tools, not the side effects of an allowed Bash command, so denying writes outside the repository (the NAS) likely needs Claude Code's sandbox settings or OS-level limits (a separate user or read-only mount); this is the open design question of the problem. (unverified)

**Difficulty:** high · **Size:** 4+ tasks (about 5–7: preflight and PATH, git sync and queue, wave loop with time limits, decisions and night state with re-plan and park, lock and push, permission setup, fake `claude` and scenario tests), new folder, CI

**Depends on:** P2, P3, P4 (calls their forms and reads their `status_check.py` output; it cannot be written against code that does not exist yet); needed by P6 (same script and state file) and P8 (documents it)

### P6. The driver writes one morning report that leads with parked features and stops

**User's words:**

> **P6. Morning report.** The script writes one report for the night, as a file and in its log. The report starts
> with what needs me:
>
> - parked features: their problems, the time of the night re-plan and what it did not fix;
> - stops.
>
> Then it lists features ready for review (branch, how to test, merge command), then what did not start and why, then
> the waves that ran, with their times. A night never reads as done while something stopped.

**Clarifications:** The report is a Markdown file on the NAS, which the user opens from their PC in the morning: the script writes it into a report folder named in its config (on the Pi, a folder on the NAS outside the repository), one file per night, and also into its log; it is never committed (user's answer, 2026-12-05). The script itself writes this folder; the night `claude` session is still denied writes outside the repository and its worktrees folder (P5). Assumed: "how to test" and the merge command of a ready feature come from its review brief `reviews/<feature>.md` on the tracking branch, which `wave-run` already writes.

**Where:** the script and its state file (P5); `status_check.py` outcome mode (P2) and parked features (P3); `reviews/<feature>.md` on the tracking branch (`skills/wave-plan/templates.md`, "review brief"); `skills/wave-plan/layout.md` "Feature review" :219 (review block format, at v2.12.0) · **Reuse:** the removed `scripts/wavedriver/report.py` and `scripts/tests/test_report.py` at `abfd0a5^` (a morning report from call records and git state)

**Likely cause:** the night report was read as "ended by done" while a stop sat in a later section; nothing orders the report by what needs the user. (unverified)

**Difficulty:** medium · **Size:** 2–3 tasks, the night folder and its tests

**Depends on:** P5 (same script and state file); P3 (parked features and their problems); needed by P8 (documents how to read the report)

### P7. Triage and planning cut vertical slices; triage prints a night schedule

**User's words:**

> **P7. Smarter cutting in triage and planning.** `wave-triage` and `wave-plan` cut the work so that night runs do not
> wait on each other:
>
> - prefer vertical slices that deliver something testable end to end over layers;
> - work that needs another problem's code goes into the same feature and part, not into a part that waits for a merge;
> - a foundation that several problems need becomes its own small first part;
> - avoid `F<k> merged` dependencies inside a plan when one feature can hold the work;
> - the triage's final answer prints a night schedule: which parts can be planned and run tonight, in which order, and
>   which wait for a merge and therefore for the next day.

**Clarifications:** Assumed: the rules change only the text of the two skills (and `difficulty.md` if the budget wording needs it); the night schedule is part of the triage's final answer, not a file.

**Where:** (line numbers at v2.12.0) `skills/wave-triage/SKILL.md` step 5 "Split into parts" :111–130 (deterministic procedure: split a group at the dependency with the fewest shared files, mark "plan after part K is merged"), step 8 answer :218; `skills/wave-plan/SKILL.md` step 4 "Features" :107–122, step 6 "Waves" :144–165 (`Depends on: F<k> merged`); `skills/wave-triage/difficulty.md` "Part budget" · **Reuse:** the existing part budget and the "plan after part K is merged" mark, which the night schedule reads

**Likely cause:** the procedure splits a dependency group by shared files, not by testable slices, so a later part waits for a merge and therefore for the next day; nothing tells the user which parts can run tonight. (unverified)

**Difficulty:** medium · **Size:** 2–3 tasks, modules `wave-triage`, `wave-plan`

**Depends on:** P1 (same files `wave-triage/SKILL.md`, `wave-plan/SKILL.md`). Shares `wave-plan/SKILL.md` with P3 and P4 in other sections ("Features", "Waves" against "Re-planning"): not a dependency

### P8. README explains the night-run setup; in-session unattended sections go away

**User's words:**

> **P8. Docs.** The README explains how to set up the night run on a Raspberry Pi or another Linux machine: install,
> config, PATH, permissions, timer, queue file, how to read the morning report and how to merge in the morning. The
> sections about unattended runs inside one session go away.

**Clarifications:** Assumed: the README of v2.12.0 restored by P1 has no section about unattended runs inside one session (`git grep` finds none), so this problem only adds the night-run section: install on the Pi (a clone of wave-method, Q5), config, PATH, permissions, timer, queue file, reading the morning report, merging in the morning.

**Where:** `README.md` (v2.12.0 sections: "Quick start" :73, "How it works" :195, "Requirements" :230, "Safety rules" :259, "Limitations" :288); `CONTRIBUTING.md` (how to run the night tests) · **Reuse:** the removed `docs/wave-driver.md` at `abfd0a5^` (requirements, options, exit codes of the old driver)

**Likely cause:** the night driver and its report are new; the README describes only interactive use. (unverified)

**Difficulty:** low · **Size:** 1 task, `README.md`, `CONTRIBUTING.md`

**Depends on:** P1 (same file `README.md`); P5 and P6 (documents their config, units and report)

## Parts

| Part | Problems | Points | Plan slug | Plan when | Command |
|---|---|---|---|---|---|
| 1 | P1, P7 | 4 | `back-to-basics-p1` | now | `/wave-plan plans/2026-12-05-back-to-basics/index.md part 1`<br>`$wave-plan plans/2026-12-05-back-to-basics/index.md part 1` |
| 2 | P2, P3, P4 | 6 | `back-to-basics-p2` | after part 1 merged | `/wave-plan plans/2026-12-05-back-to-basics/index.md part 2`<br>`$wave-plan plans/2026-12-05-back-to-basics/index.md part 2` |
| 3 | P5 | 5 | `back-to-basics-p3` | after part 2 merged | `/wave-plan plans/2026-12-05-back-to-basics/index.md part 3`<br>`$wave-plan plans/2026-12-05-back-to-basics/index.md part 3` |
| 4 | P6, P8 | 3 | `back-to-basics-p4` | after part 3 merged | `/wave-plan plans/2026-12-05-back-to-basics/index.md part 4`<br>`$wave-plan plans/2026-12-05-back-to-basics/index.md part 4` |

Part status is not written here: a part is planned when its plan folder `plan-<K>/` exists; it is done when every
feature in that plan is `✅ merged`.

Why this cut: every problem depends on P1, which restores the files the others change, so P1 is the foundation
and goes first; P7 changes only triage and planning text and rides with it, so parts 2–4 are already cut by the new
rules. P2, P3 and P4 change the same `wave-run`, `wave-plan` re-plan and `status_check.py` code and form one part.
P5 is `high` of size 4+ and goes alone. P6 needs P5's script and state file, and P8 documents both, so they come
last.

## Assumptions

- The changelog keeps every entry; the next release is v3.0.0 with one entry that says what was removed and why (P1).
- "No file mentions `wave-auto`, autonomous flow or integration branches" excludes, besides the changelog and
  `plans/archive/`, the user's untracked list `docs/lists/2026-12-05-back-to-basics.md` and this index until it is
  archived.
- The unmerged index `origin-plan-resume` (branches `triage/origin-plan-resume`,
  `feat/origin-plan-resume/F1-remote-resume` with a WIP commit, worktree `origin-plan-resume-triage`) is about
  resuming `wave-auto` and is obsolete after P1; triage leaves it alone, the user deletes it.
- Line numbers in **Where** of P2–P8 are taken at `v2.12.0`, the state part 1 restores; the plan of a later part
  reads them again against the merged code.
- The night driver runs on Linux only; its tests run in CI (`ubuntu-latest`) and skip where bash or `flock` is
  missing (P5).
- The night session may write the repository and `../<repo-folder>.worktrees/`; everything else is denied (P5).
- `status_check.py` gains a machine-readable outcome in a line format for the script (P2), and the
  `earlier-wave-open` check with the parked-feature rule (P3).
- The morning report is a file in a report folder from the script's config, on the NAS so the user reads it from
  their PC; never committed (P6, user's answer, 2026-12-05).

## Open questions

- none (all five answered on 2026-12-05)

## Context (verbatim from the user's list)

### Goal

In the evening I give a batch of features, go to sleep, and review finished features in the morning. Triage and
planning happen by day, with me. At night only waves run, mechanically, started by a short script on a Raspberry Pi.
Since v2.13.0 the skills have grown too complex to follow, and `wave-auto` still does not finish a night unattended.

### What happened (night run on a Raspberry Pi, early December 2026)

- The service that started the night session had no Node on its PATH: the version manager is set up only in the
  interactive shell profile. Some subagents found Node by guessing; the subagent of wave 7 did not and stopped
  `capability-missing`. The coordinator then reported the run as "ended by done"; the stop showed up only in a later
  section of the report.
- A night re-plan grew plan 2 from 3 features to 21 tasks in 9 waves (4 waves dropped), added a test matrix over
  three browser engines and installed system libraries with apt.
- The night's branches stayed only on the Pi. Nothing was pushed, so the work could not be reviewed from another
  machine.

### Decisions already made

- Triage and planning by day. At night only `wave-run`, plus at most one unattended re-plan per feature per night.
- A part that needs code of another part that is not merged yet is planned the next day, after that merge, never at
  night.
- When a feature fails again after its night re-plan, only that feature is parked until morning. The other features
  of the plan keep running in the next waves.
- The script makes every decision that needs counting or ordering. Skills never decide when the night is over.
- Nothing is merged into `main` at night. Features wait for my review.

### Acceptance

- On a test repository with two queued plans, one of which has a task that keeps failing, the script runs the night
  to the end. The failing feature is re-planned once and then parked. The other features of the same plan, and the
  other plan, finish and wait for review. The report starts with the parked feature.
- A night started from a service without the interactive shell profile finds Node through the script's config, or
  stops at once with a clear message.
- After a reboot in the middle of the night, the next start continues without redoing finished waves.
- Nothing is merged into `main`. In the morning, the tracking and feature branches are on origin.
- `skills/` holds four skills. No file mentions `wave-auto`, autonomous flow or integration branches, except the
  changelog and archived plans.

### Later, not in this list

- Codex as a second executor at night (`codex exec`), with the split of long files that it needs.
- One retry of a failed task on a stronger model before parking.
