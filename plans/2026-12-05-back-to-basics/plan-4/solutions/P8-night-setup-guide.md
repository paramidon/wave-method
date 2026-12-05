# P8. README explains the night run on a Linux host

User problem: the README explains how to set up and use the night run on a Raspberry Pi or another Linux machine —
install, config, PATH, permissions, timer, queue file, reading the morning report, merging in the morning; sections
about unattended runs inside one session go away · feature F1

## Cause

`README.md` (315 lines at `5d98dfa`) describes only interactive use. The night driver of part 3 (`night/`) is
documented only by comments in `night/night.conf.example`, `night/queue.example`, `night/wave-night.service` and
`night/wave-night.timer`. `README.md:268` ("Nothing is ever pushed.") is false since part 3: the driver pushes plan
and feature branches. `CONTRIBUTING.md:21–25` lists the checks without the night tests. The README has no section
about unattended runs inside one session any more (`git grep -n -i -e wave-auto -e autonomous -e "integration/" --
README.md CONTRIBUTING.md` prints nothing at `5d98dfa`), so nothing has to be removed.

## Approach

One new top-level section `## Night runs on Linux` in `README.md`, placed after "Quick start" (before "Is this another
SDLC?"), with a line in "Contents". It is written in two tasks of F1:

- task C (wave 1) writes everything except the morning: the subsections "What runs at night", "What you need",
  "Install", "Config", "PATH", "Permissions", "Queue", "Timer", "First night", and fixes "Safety rules",
  "Requirements" and "Limitations";
- task D (wave 2) adds the last subsection "In the morning" (the report, then reviewing and merging from another
  machine) and the night tests in `CONTRIBUTING.md`.

The README stays the user guide: commands and facts, no internals (the journal format, bwrap flags). The example files
under `night/` stay the reference for every field; the README links them. Keep the README's style: short sentences,
a blank line around every list, table and fenced block, fenced blocks tagged `bash` for shell commands.

## Facts the text must state (all from the code at `5d98dfa` plus P6 of this plan)

What runs at night (`night/run.sh:1–5`, part 3's README "How to try"):

- `night/run.sh` is a Bash script for Linux only. Started by a systemd timer (or cron), it works through a queue of
  plan folders in order, runs each next wave as `claude -p "/wave-method:wave-run <plan folder> <N> unattended"` in a
  fresh, confined session, re-plans a feature with new problems at most once per night
  (`/wave-method:wave-plan <plan folder> replan F<k> unattended max <MAX_TASKS>`), parks a feature that fails again
  and goes on with the other features, never merges anything into `main`, and at the end pushes the plans' tracking
  and feature branches to `origin` (never `main`, never task branches or tags).
- Day and night: triage and planning happen by day, with you; merge the plan into `main` and push `main` (the
  driver reads a queued plan on `main` of `origin`); at night only waves and at most one unattended re-plan per
  feature run; in the morning you review and merge.
- Exit codes: 0 every queued plan is ready for review, or the window is closed; 1 something needs you (a park, a
  stop, a skip, a failed push, an interrupted run); 2 configuration, preflight, lock or safety error.

What you need (`night/run.sh:84–86`, `night/session.sh:115–118,183`, `night/wave-night.service:6–19`):

- a Linux host (for example a Raspberry Pi with a 64-bit OS) and a dedicated unprivileged account `wave-night`
  without sudo rights;
- `bash`, `git`, `python3` (and `python`), GNU `timeout`, `flock`, `bwrap` (bubblewrap), `socat`, `node` and the
  native Claude Code CLI `claude`;
- unprivileged user namespaces enabled (no AppArmor or sysctl rule that blocks them, for example
  `kernel.apparmor_restrict_unprivileged_userns=0` on Ubuntu 24.04); without them the driver refuses to run;
- a credential for the CLI in `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN`, from a root-owned file with mode 0600
  that the service loads (`EnvironmentFile=/etc/wave-night/credentials`), never in the config or the queue;
- every tool your project's check needs, installed beforehand: night sessions cannot install packages.

Install (paths of the examples, `night/wave-night.service`, `night/night.conf.example`):

1. Clone wave-method to `/opt/wave-method`, writable by root only. The night sessions load the skills from this clone
   (`--plugin-dir`), so the script, the skills and `status_check.py` always have one version. Update it with
   `git -C /opt/wave-method pull` by day.
2. Clone your project for `wave-night` (for example `/srv/app`), on `main`, with `origin` as its only remote and a push
   URL without a password (SSH key or credential helper of the account). The driver uses the sibling folder
   `/srv/app.worktrees` for worktrees.
3. Create `/etc/wave-night/` with `night.conf` (from `night/night.conf.example`), `queue` (from `night/queue.example`)
   and `credentials`; a state folder `/var/lib/wave-night/app` owned by `wave-night`; the report folder.
4. Copy `night/wave-night.service` and `night/wave-night.timer` to `/etc/systemd/system/`, then
   `systemctl daemon-reload` and, after the first night below, `systemctl enable --now wave-night.timer`.

Config (one row per field of `night/night.conf.example`, plus `REPORT_DIR` of P6):

| Field | Meaning |
|---|---|
| `REPO` | the project clone the driver works in |
| `QUEUE` | the queue file |
| `STATE_DIR` | local folder for the night journals, one `<YYYY-MM-DD>.tsv` per night |
| `REPORT_DIR` | folder for the morning reports, one `<YYYY-MM-DD>.md` per night (for example on a NAS); empty → the report goes only to the service log |
| `PATH` | the only PATH the driver and its sessions use |
| `CHECK` | the project's offline check, a Bash array, one argument per element |
| `MODEL`, `REPLAN_MODEL` | models for waves and for the night re-plan |
| `START`, `END` | the night window, local `HH:MM`; nothing starts outside it |
| `CALL_SECONDS` | time limit of one call |
| `MAX_TASKS` | most new tasks one night re-plan may add (default 3) |
| `BUDGET_USD` | spending cap of one night for all calls and restarts; empty → no cap |
| `GUARD_EXTRA` | extra globs of files whose change parks a feature, besides dependency and CI files |

All paths are absolute and separate: `REPO`, its worktrees folder, the wave-method clone, `QUEUE`, the config,
`STATE_DIR` and `REPORT_DIR` must not lie inside each other. The config is trusted Bash: keep it free of secrets.

PATH (`night/run.sh:78–87`, `night/night.conf.example:14–16`): the service reads no shell profile, so a Node version
manager set up in `~/.bashrc` is invisible at night. Put the directories of `node` and `claude` into `PATH` in the
config, for example `PATH=/home/wave-night/.nvm/versions/node/v22.11.0/bin:/opt/claude/bin:/usr/local/bin:/usr/bin:/bin`
(no relative or empty entries, nothing under the project or its worktrees). Before anything else the driver checks
every executable it needs and stops with `missing required executable: node (PATH=…)`, exit 2, without a model call.

Permissions (`night/permissions.json`, `night/session.sh`, part 3's solution "Session boundary (A)"):

- each night session runs inside bubblewrap: it can write only the project clone and its worktrees folder; the
  wave-method clone and the system are read-only; the rest of the file system (home folders, other projects, the
  NAS, the state and report folders, the credentials) is not visible;
- inside, Claude Code runs with its sandbox on and explicit rules: reading, editing, git (without push, fetch or
  pull), the plan checker and the configured check; denied: `sudo` and other privilege tools, package managers
  (`apt`, `pip`, `npm`, `npx`, `cargo install`, …), `curl`, `wget`, `ssh`, web fetch and web search; the check runs
  without network; never full access, never a permission bypass;
- after each wave the driver parks a feature whose branch changes a dependency or CI file (`package.json`, lock files,
  `requirements*.txt`, `pyproject.toml`, `.github/workflows/…`, … and `GUARD_EXTRA`);
- the driver itself, not a session, pushes branches and writes the state and the report.

Queue (`night/queue.example`): one plan folder per line, repository-relative (`plans/<date>-<slug>` or
`plans/<date>-<topic>/plan-<K>`), run in file order; blank lines and `#` comments are ignored; a malformed line stops
the night before any call. Edit it by day; changing the queue or the config during a night stops the next start of
that night.

Timer (`night/wave-night.timer`): it starts the service at 22:00 and 2 minutes after boot; the driver itself keeps to
`START`–`END`. A restart in the same night (a reboot) continues from the journal and Git without repeating a finished
wave. Cron alternative: the two lines in the timer file's comment; cron does not load the credentials file, so its
wrapper exports the credential itself. Read the log with `journalctl -u wave-night.service`.

First night:

1. On the host, as `wave-night`, run the night tests in the wave-method clone:
   `python3 -B -m unittest discover -s night/tests -v` (they use a stand-in Claude and make no paid call; tests of
   real isolation are skipped only where bubblewrap or `socat` is missing, which the output names).
2. Start the service once by hand outside the window: `systemctl start wave-night.service`; the log says
   `outside the night window …; nothing launched`.
3. Make the first real night a watched one with a small `BUDGET_USD` (for example `1.00`) and one short plan, and read
   the log and the report afterwards: the real Claude CLI has not yet run under these settings (part 3, I5).

In the morning (task D; report of P6):

- The report is `<REPORT_DIR>/<YYYY-MM-DD>.md`, named by the date the night started, and the same text is in the log
  (lines `night report: …`). It is rewritten at the end of every run of that night, so after a reboot it still covers
  the whole night. Its title says `all queued plans are ready for review` only when nothing needs you; otherwise
  `needs attention` or `stopped for safety`.
- Its sections, in order: "Needs you" — "Parked features" (each with its open problems, the time and result of its
  night re-plan, what is still open, its branch and the `/wave-plan <plan folder>` command for the day re-plan) and
  "Stops" (night-wide stops first, then each plan that stopped, calls left open, branches not pushed); "Ready for
  review" (per feature: branch, essence, how to test, merge command); "Did not start" (waves not started and why);
  "Waves that ran" (a table with start and end time, plan, call, cost, result). Show a short excerpt: a title line,
  one parked feature item and one ready feature block, taken from the template in
  `solutions/P6-morning-report.md`, "Sections, in this order".
- Review from another machine, in your own clone (where the plan was written by day):

  ```bash
  git fetch origin
  git -C ../<repo>.worktrees/<slug>-plan merge --ff-only origin/plan/<slug>
  git fetch origin "refs/heads/feat/<slug>/*:refs/heads/feat/<slug>/*"
  ```

  The second command brings the night's statuses into your tracking worktree; the third creates or fast-forwards the
  feature branches (git refuses to move a branch that has local commits or is checked out, and says so). Then follow
  "How to test" of each ready feature and merge it as by day: `/wave-run <plan folder> merge F<k>`. Finally push what
  the next night needs: `git push origin main plan/<slug>`. The driver fast-forwards its clone to both; a plan branch
  that diverged on the two sides stops that plan for the night.
- A parked feature: re-plan it by day with `/wave-plan <plan folder>`, merge and push as above, and leave the plan in
  the queue: the next night continues with the new waves.

Other README edits (task C):

- "Contents": add `- [Night runs on Linux](#night-runs-on-linux)` after "Quick start".
- "Requirements": one item — `Linux, bash and the tools of [Night runs on Linux](#night-runs-on-linux)` only for night
  runs; the skills themselves stay cross-platform.
- "Safety rules": replace "Nothing is ever pushed." with "The skills never push. The night driver pushes only the
  plans' tracking and feature branches, never `main`." Keep the other rules.
- "Limitations": one item — the night driver runs on Linux only and has so far been tested with a stand-in Claude
  CLI and in WSL; make the first night a watched one.

`CONTRIBUTING.md` (task D): in "Run the checks", add the night tests after the existing three commands:
`python -B -m unittest discover -s night/tests -v`, with one sentence: they need Linux with bash and flock (on
Windows: WSL), real isolation tests also need bubblewrap and socat; elsewhere they are skipped.

## Limits

- Write only facts listed above or read from the named files; if the code contradicts a fact here, follow the code
  and say so in the report.
- Do not document internals (journal rows, bwrap mount lists, checker modes) beyond what a user needs.
- The README stays one file; no new doc files.

## Acceptance tests

1. `README.md` has `## Night runs on Linux` after `## Quick start` and before `## Is this another SDLC?`, with the
   subsections "What runs at night", "What you need", "Install", "Config", "PATH", "Permissions", "Queue", "Timer",
   "First night" (task C) and "In the morning" (task D), in this order; "Contents" links it.
2. The config table lists exactly the fields of `night/night.conf.example` plus `REPORT_DIR` (14 fields); a check:
   every `^[A-Z_]+=` name in the example config appears in the README section.
3. `git grep -n "Nothing is ever pushed" -- README.md` prints nothing; the safety rules say the driver pushes only plan
   and feature branches, never `main`.
4. The morning subsection contains the three fetch commands, the merge command in the `/wave-run … merge F<k>` form
   and `git push origin main plan/<slug>`.
5. `CONTRIBUTING.md` names `python -B -m unittest discover -s night/tests -v`.
6. `git diff --check` is clean; every list, table and fenced block has a blank line before and after.
