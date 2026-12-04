# Back to basics — index

- Index: `plans/2026-12-05-back-to-basics/index.md` · created 2026-12-05 · base: f15fdae · triaged 2026-12-05 00:28 – (running)

## Overview

| P | Summary | Cluster |
|---|---|---|
| P1 | Roll skills, examples, docs, installers back to v2.12.0; re-apply 11 later fixes | skills |
| P2 | Add an unattended form of `wave-run` that never asks: fixed answer or stop | skills |
| P3 | Add the feature status `⏸ parked`: skip its tasks, no stops, checked by code | skills |
| P4 | Add an unattended one-feature re-plan form of `wave-plan` with code-checked limits | skills |
| P5 | Write the night driver shell script with its config, state, lock, push and tests | night-driver |
| P6 | The driver writes one morning report that leads with parked features and stops | night-driver |
| P7 | Triage and planning cut vertical slices; triage prints a night schedule | skills |
| P8 | README explains the night-run setup; in-session unattended sections go away | night-driver |

## Clusters

| Cluster | Area | Problems |
|---|---|---|
| skills | the wave skills under `skills/`, `status_check.py`, examples | P1, P2, P3, P4, P7 |
| night-driver | a new driver script outside the skills, its tests, the README | P5, P6, P8 |

## Open questions

Asked 2026-12-05, waiting for answers:

- Q1 · P1: all 15 files of `docs/rehearsals/` mention `wave-auto`, autonomous flow or integration branches, `end-to-end-manual.md` included — (a) delete the whole folder; (b) keep `end-to-end-manual.md` and remove the mentions.
- Q2 · P1: at v2.12.0 a Codex session cannot name its model, so the tier gate stops it on every medium/high task; the v2.13.0 model lookup and exact GPT IDs fixed that — (a) remove them as listed; (b) keep the model lookup and GPT IDs, remove only the permission-profile work.
- Q3 · P4: how code checks "no new dependency, package, system tool or test engine" — (a) the plan check covers task count, other features and appended waves; dependencies are guarded at run time (permissions deny package managers; after each wave the script checks that the feature branch changes no dependency or CI file); (b) (a) plus a word search of new task prompts for install commands.
- Q4 · P5: form of the script; a Python overnight driver was removed in `abfd0a5` (`scripts/wave_driver.py`, `scripts/wavedriver/`, tests with `fake_claude.py`, `docs/claude-print-mode.md`) — (a) a new short bash script, outcome from `status_check.py` in a line format, tests in Python with a fake `claude`, pieces borrowed from the removed driver; (b) revive the removed Python driver and cut it down to waves; (c) bash with bash tests.
- Q5 · P5: where the script lives — (a) a top-level folder of this repository, run from a clone of wave-method on the Pi, passing the clone's skills to `claude`; (b) inside the plugin's `skills/` folder, installed with the skills.

## Source list (verbatim)

### Back to basics: a simple night driver instead of wave-auto

#### Goal

In the evening I give a batch of features, go to sleep, and review finished features in the morning. Triage and
planning happen by day, with me. At night only waves run, mechanically, started by a short script on a Raspberry Pi.
Since v2.13.0 the skills have grown too complex to follow, and `wave-auto` still does not finish a night unattended.

#### What happened (night run on a Raspberry Pi, early December 2026)

- The service that started the night session had no Node on its PATH: the version manager is set up only in the
  interactive shell profile. Some subagents found Node by guessing; the subagent of wave 7 did not and stopped
  `capability-missing`. The coordinator then reported the run as "ended by done"; the stop showed up only in a later
  section of the report.
- A night re-plan grew plan 2 from 3 features to 21 tasks in 9 waves (4 waves dropped), added a test matrix over
  three browser engines and installed system libraries with apt.
- The night's branches stayed only on the Pi. Nothing was pushed, so the work could not be reviewed from another
  machine.

#### Decisions already made

- Triage and planning by day. At night only `wave-run`, plus at most one unattended re-plan per feature per night.
- A part that needs code of another part that is not merged yet is planned the next day, after that merge, never at
  night.
- When a feature fails again after its night re-plan, only that feature is parked until morning. The other features
  of the plan keep running in the next waves.
- The script makes every decision that needs counting or ordering. Skills never decide when the night is over.
- Nothing is merged into `main` at night. Features wait for my review.

#### Problems

**P1. Roll the skills back to v2.12.0 and keep only a few later fixes.** Restore `skills/`, `examples/`, README,
CONTRIBUTING, the installers and the plugin manifests to v2.12.0, then re-apply only these:

- a task adds its own files by name and never commits generated files (v2.13.0);
- `wave-run` checks every commit of a task for out-of-scope paths and never cleans them up with a new commit
  (v2.13.0);
- a task keeps `Wave-Model` in one trailer block with any other trailer, and the tier gate reads it with git
  (v2.13.0);
- a wave file's `Merged` line takes its time from the merge commit, not from the clock (v2.13.0);
- `status_check.py` reports a Merged hash on a feature that is not ✅ merged (`merged-fields`) (v2.13.0);
- every skill launches at most the environment's parallel limit of subagents at once (v2.13.0);
- the fixes to example 01 from the end-to-end runs (v2.13.0);
- task subagents write commit messages and files without a byte order mark, and `wave-run` sends a task whose commit
  subject or new file starts with one back to its fix loop (v2.15.0);
- `wave-run` sends a task whose commit subject does not start with `<plan> <feature-id> / <task-id>: ` back to its
  fix loop, where `<plan>` is the plan's slug (v2.15.0);
- the task-mode commit rules live in `wave-run/task-mode.md`, "Commit rules" (v2.15.0);
- `wave-status` takes leftover worktrees only from `git worktree list` and suggests `git worktree prune` for one whose
  folder is gone (v2.15.0).

Everything else added in v2.13.0–v2.15.0 goes away:

- `wave-auto` with its navigator, scripts and tests;
- autonomous flow and `wave-run/autonomous.md`;
- integration branches, `integration/all-features` and claim refs;
- the flow switch and re-plan escalation;
- the coordinated phases of `wave-triage`;
- the Codex permission and model-lookup work;
- the split of `layout.md` and `test_layout.py`;
- example 03 and the rehearsal docs of removed features.

Plans in `plans/archive/` stay as history. The changelog gets one entry that says what was removed and why. The next
release is a major version.

**P2. `wave-run` runs a wave unattended.** The night script needs a form such as
`/wave-run <plan folder> <N> unattended` that never asks me anything. Each question of v2.12.0 either gets a fixed
answer or becomes a stop:

- open problems of a feature that is not parked → stop `open-problems` (the script re-plans or parks before the wave,
  so this means a bug in the script);
- leftover task branches → stop `leftover-branches`;
- a ready feature becomes `👀 review` and waits, with no merge and no question.

The form never merges into `main` and never pushes. The script reads the outcome from git through `status_check.py`,
not from the session's text.

**P3. Park a feature.**

- A feature status `⏸ parked` with `Waiting for: morning — <problem IDs>`.
- The unattended form takes `park <F-IDs>`, and the "wave N started" commit records those features as parked.
- Their tasks in this wave and in later waves are skipped and marked `⏸`. Their open problems raise no stop.
- `earlier-wave-open` no longer blocks when every task of the earlier wave that is not ✅, ⚠️ or ➖ belongs to a parked
  feature. This check lives in `status_check.py`, with tests, not only in skill text.
- By day, a re-plan of a parked feature moves all its unfinished tasks into new waves at the end of the plan and
  clears `⏸`.
- `wave-status` shows parked features with their reason.
- Features that depend on a parked feature (`F<k> merged`) wait, as before.

**P4. Re-plan one feature unattended.** The night script needs a form such as
`/wave-plan <plan folder> replan F<k> unattended` that plans fixes only for the open problems of that feature. The
re-plan:

- never asks, but records an assumed reading or stops;
- changes no other feature;
- adds no new dependency, package, system tool or test engine;
- adds at most 3 tasks (a setting).

A re-plan that would break a limit stops, and the script parks the feature. The limits are checked by code after the
re-plan (the script or `status_check.py`), not left to the model.

**P5. Night driver script.** A short shell script, started by a systemd timer or cron on a Linux machine such as a
Raspberry Pi. It:

- sets PATH itself from its config (for example, from the Node version manager's environment) and checks that
  `claude`, `node`, `git` and the project's check command run before the first wave; if they do not, it ends at once
  with a clear message;
- runs `git fetch`, fast-forwards local `main` and the queued plans' branches to origin, and ends a plan for the night
  if its branch has diverged;
- works through a queue of plan folders, in order, from a file I edit by day;
- runs each wave as `claude -p` in a fresh session, with the model from its config, a time limit per wave and limits
  for the night (a time window and, if the CLI supports one, a budget);
- after each wave, reads the result with `status_check.py`:
  - a feature with new problems gets one unattended re-plan (P4) per night;
  - a feature that fails again is parked (P3);
  - a stop that needs me ends the plan for the night, and the script moves on to the next plan;
- keeps its own state for the night (re-plan counts, parked features) in one file, so a restart after a reboot
  continues from git and that file;
- takes a lock, so two runs never overlap;
- never merges into `main`, and at the end pushes the plans' tracking and feature branches (never `main`) so that I
  can review from another machine;
- runs `claude` with a permission setup that allows editing the repository, git and the project's checks, and denies
  `sudo`, package managers, network installs and writes outside the repository (a NAS with other projects is mounted
  on the Pi); never full access.

Tests use a fake `claude` that plays out each outcome on a local bare repository: a green wave, a failing task, a
re-plan that fixes it, a re-plan that does not, a stop and a timeout.

**P6. Morning report.** The script writes one report for the night, as a file and in its log. The report starts
with what needs me:

- parked features: their problems, the time of the night re-plan and what it did not fix;
- stops.

Then it lists features ready for review (branch, how to test, merge command), then what did not start and why, then
the waves that ran, with their times. A night never reads as done while something stopped.

**P7. Smarter cutting in triage and planning.** `wave-triage` and `wave-plan` cut the work so that night runs do not
wait on each other:

- prefer vertical slices that deliver something testable end to end over layers;
- work that needs another problem's code goes into the same feature and part, not into a part that waits for a merge;
- a foundation that several problems need becomes its own small first part;
- avoid `F<k> merged` dependencies inside a plan when one feature can hold the work;
- the triage's final answer prints a night schedule: which parts can be planned and run tonight, in which order, and
  which wait for a merge and therefore for the next day.

**P8. Docs.** The README explains how to set up the night run on a Raspberry Pi or another Linux machine: install,
config, PATH, permissions, timer, queue file, how to read the morning report and how to merge in the morning. The
sections about unattended runs inside one session go away.

#### Acceptance

- On a test repository with two queued plans, one of which has a task that keeps failing, the script runs the night
  to the end. The failing feature is re-planned once and then parked. The other features of the same plan, and the
  other plan, finish and wait for review. The report starts with the parked feature.
- A night started from a service without the interactive shell profile finds Node through the script's config, or
  stops at once with a clear message.
- After a reboot in the middle of the night, the next start continues without redoing finished waves.
- Nothing is merged into `main`. In the morning, the tracking and feature branches are on origin.
- `skills/` holds four skills. No file mentions `wave-auto`, autonomous flow or integration branches, except the
  changelog and archived plans.

#### Later, not in this list

- Codex as a second executor at night (`codex exec`), with the split of long files that it needs.
- One retry of a failed task on a stronger model before parking.
