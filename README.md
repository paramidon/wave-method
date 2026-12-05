# wave-method

**Plan once with a strong model, execute in parallel with cheaper ones, merge only what is finished and reviewed.**

wave-method is a set of four agent skills for **Claude Code** and **OpenAI Codex** that turn a list of problems
into merged commits: triage → design → waves of parallel subagent tasks in git worktrees → one review branch per
finished feature → merges you approve.
All state lives as plain Markdown in your repository, so any session (or any person) can pick up where the last
one stopped.

> Status: experimental (see [releases](https://github.com/paramidon/wave-method/releases)). MIT licensed.

![Plan with a strong model, review, run waves with cheaper models, review and merge finished features](docs/images/workflow-simple.svg)

## Contents

- [Install](#install)
- [Quick start](#quick-start)
- [Night runs on Linux](#night-runs-on-linux)
- [Is this another SDLC?](#is-this-another-sdlc)
- [How it works](#how-it-works)
- [Requirements](#requirements)
- [When to use it](#when-to-use-it)
- [When not to use it](#when-not-to-use-it)
- [Safety rules](#safety-rules)
- [Customising](#customising)
- [Limitations](#limitations)
- [Versioning and contributing](#versioning-and-contributing)

## Install

You need git, and Claude Code or Codex (see [Requirements](#requirements)).

### Claude Code plugin (recommended for Claude Code)

In Claude Code, add this repository as a plugin marketplace and install the plugin:

```
/plugin marketplace add paramidon/wave-method
/plugin install wave-method@wave-method
```

The skills are then available in every project; update them from `/plugin`. Plugin skills may also be called
with the plugin prefix (`/wave-method:wave-plan`), which you need only if another skill has the same name. To
share the plugin with your team, commit the marketplace and plugin to the project's `.claude/settings.json`
(`extraKnownMarketplaces` and `enabledPlugins`).

### Installer (Codex, or a copy inside the project)

Clone this repository and run the installer against your project. It copies the skills into `<project>/.claude/skills/` and links them into
`<project>/.agents/skills/` for Codex.

Windows (PowerShell):

```powershell
git clone https://github.com/paramidon/wave-method.git
.\wave-method\install.ps1 -Target C:\path\to\your-project
```

macOS / Linux:

```bash
git clone https://github.com/paramidon/wave-method.git
./wave-method/install.sh /path/to/your-project
```

Options: `-Force` / `--force` replaces existing `wave-*` skill folders (use it to upgrade); `-NoCodex` /
`--no-codex` skips the Codex links. Add `.agents/` to your project's `.gitignore` if you use the links.

Manual install: copy the four folders of `skills/` into one skills folder that your agent reads (for example
`<project>/.claude/skills/` or `<project>/.agents/skills/`). Keep them side by side: the skills refer to each other
by paths relative to that folder (`wave-plan/layout.md`).

## Quick start

Commands are shown for Claude Code (`/…`); in Codex type the same command with `$` (`$wave-plan …`). Every skill
ends by printing the next command in both forms. Start each step in a **fresh session**.

### 1. Plan

Give `wave-plan` your list in one message (a high-tier model is recommended for planning):

```
/wave-plan fix the flaky LoginTest; add CSV export to the reports page; rename the config key cache_ttl to cache_ttl_s
```

It reads the code, asks its questions once, writes a plan folder `plans/<date>-<slug>/` on the branch
`plan/<slug>`, merges it into `main` and prints the plan:

| Feature | Problems | Tasks (wave) |
|---|---|---|
| F1 `login-test-stability` | P1 | A (1) |
| F2 `reports-csv-export` | P2 | B (1), D (2) |
| F3 `cache-ttl-unit` | P3 | C (1) |

### 2. Review

Open `plans/<date>-<slug>/README.md` and the files under `solutions/` and `waves/`. Change anything you disagree
with — it is plain Markdown.

### 3. Run each wave

A medium-tier model is enough for running:

```
/wave-run plans/2026-11-02-csv-export 1
```

Wave 1 runs A, B and C at the same time, each in its own git worktree. When it ends, F1 and F3 are ready; F2 waits
for its task D. Nothing is merged yet: `wave-run` shows each ready feature on its own branch
(`feat/csv-export/F1-login-test-stability`, `feat/csv-export/F3-cache-ttl-unit`) in a short block — what changes
for you, and a few steps to test it by hand with what you should see — and asks about each one. The full brief is
kept in the plan folder (`reviews/<feature>.md`). Answer `merge F1`, `later`, or `problems F1: …` (which go to the
next re-plan). A feature
you leave for later is merged with:

```
/wave-run plans/2026-11-02-csv-export merge F3
```

A feature branch holds only its own feature, so each one can be reviewed and merged alone, in any order. Then:

```
/wave-run plans/2026-11-02-csv-export 2
```

![Wave 1 runs tasks A, B, C in parallel; F1 and F3 are ready for review; F2 waits for task D in wave 2](docs/images/waves-example.svg)

### 4. Check progress, fix problems

```
/wave-status
```

shows what each feature is waiting for (features waiting for your review come with the same short block), running
waves, and the next command. If a wave reports problems, re-plan
them with `/wave-plan plans/2026-11-02-csv-export`.

### A long backlog

For more than one plan's worth of work (dozens of issues), start with triage:

```
/wave-triage <paste 45 issues>
```

It writes `plans/<date>-<topic>/index.md` with parts sized for one plan each, and prints one command per part, for
example `/wave-plan plans/<date>-<topic>/index.md part 1`. Parts without dependencies can be planned in parallel.
The answer ends with a night schedule: the parts you can plan today and run tonight, in order, and the parts that wait
for a merge until the next day.

### Example plans

[`examples/`](examples/) has two complete plans written from scratch, as `wave-plan` produces them:

- [`01-greenfield-todo-cli`](examples/01-greenfield-todo-cli/) — a new Python tool from an empty repository: two
  waves, a contract between them, design files with acceptance tests.
- [`02-bugfix-batch`](examples/02-bugfix-batch/) — three small fixes in an existing app: one wave, three features.

## Night runs on Linux

### What runs at night

On a Raspberry Pi or another Linux host, systemd or cron starts the Bash driver [`night/run.sh`](night/run.sh).
It takes plans in queue order and runs each next wave in a fresh, confined session.

```bash
claude -p "/wave-method:wave-run <plan folder> <N> unattended"
claude -p "/wave-method:wave-plan <plan folder> replan F<k> unattended max <MAX_TASKS>"
```

The driver can re-plan a feature with new problems once per night. If it fails again, the driver parks it
and continues with the other features.

Triage and plan by day, then merge the plan into `main` and push `main` to `origin`. The driver reads queued
plans from that branch. At the end it pushes only the plans' tracking and feature branches to `origin`.
The driver never merges into `main`. You review and merge in the morning.

Exit code `0` means all plans are ready for review or the window is closed. Code `1` means the run needs your
attention after a park, stop, skip, failed push or interruption. Code `2` means a configuration, preflight, lock
or safety error.

### What you need

- A Linux host, such as a Raspberry Pi with a 64-bit OS, and a dedicated unprivileged account `wave-night` without sudo rights.
- Bash, Git, `python3` and `python`, GNU `timeout`, `flock`, bubblewrap (`bwrap`), `socat`, `node` and the native Claude Code CLI (`claude`).
  Ubuntu 26.04 ships the uutils `timeout`, which the driver refuses; install GNU coreutils there with
  `sudo apt install coreutils-from-gnu`.
- Unprivileged user namespaces. The driver refuses to run if an AppArmor or sysctl rule blocks them. On Ubuntu 24.04,
  check `kernel.apparmor_restrict_unprivileged_userns` if AppArmor blocks the driver.
- An `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN` in the root-owned `/etc/wave-night/credentials` file with mode `0600`.
  systemd loads it through `EnvironmentFile`. Keep the credential out of the config and queue.
- All tools required by your project's check installed in advance. Night sessions cannot install packages.

### Install

1. As root, clone wave-method to `/opt/wave-method` and keep it writable only by root. The driver loads the skills
   with `--plugin-dir` from this clone, keeping the driver, skills and `status_check.py` on the same version.
   Update the clone by day.

   ```bash
   git clone https://github.com/paramidon/wave-method.git /opt/wave-method
   git -C /opt/wave-method pull
   ```

2. Clone your project for `wave-night` at a path such as `/srv/app`. Check out `main` and keep `origin` as the only
   remote. Configure a push URL that works without a password prompt, using the account's SSH key or credential helper.
   The driver uses the sibling folder `/srv/app.worktrees`. Give `wave-night` ownership of both folders.
3. Create `/etc/wave-night/` with `night.conf` from [`night.conf.example`](night/night.conf.example), `queue` from
   [`queue.example`](night/queue.example) and the private `credentials` file. Create the state folder
   `/var/lib/wave-night/app` and give `wave-night` ownership. If saving reports to a folder, create it and give
   `wave-night` write access.
4. Install the example systemd units as root. Enable the timer after the First night steps below.

   ```bash
   cp /opt/wave-method/night/wave-night.{service,timer} /etc/systemd/system/
   systemctl daemon-reload
   ```

### Config

The driver sources `night.conf` as trusted Bash. Keep it free of secrets. Use absolute paths for the project clone,
its worktrees folder, the wave-method clone, the queue and config files, and the state and report folders. Keep these locations separate with no nesting.

| Field | Meaning |
|---|---|
| `REPO` | Project clone the driver works in |
| `QUEUE` | Queue file |
| `STATE_DIR` | Local folder for night journals, one `<YYYY-MM-DD>.tsv` per night |
| `REPORT_DIR` | Folder for morning reports, one `<YYYY-MM-DD>.md` per night. If empty, the report goes only to the service log. |
| `PATH` | The only PATH the driver and its sessions use |
| `CHECK` | Offline project check as a Bash array, one argument per element |
| `MODEL`, `REPLAN_MODEL` | Models for waves and for the night re-plan |
| `START`, `END` | Local night window in `HH:MM`. Calls only start within the window. |
| `CALL_SECONDS` | Time limit for one call |
| `MAX_TASKS` | Maximum new tasks per night re-plan, default `3` |
| `BUDGET_USD` | Spending cap for one night, shared by all calls and restarts. An empty value disables the cap. |
| `GUARD_EXTRA` | Extra file globs whose changes park a feature, in addition to dependency and CI files |

### PATH

The service reads no shell profile, so a Node version manager set up in `~/.bashrc` is invisible to it.
Put the directories for `node` and `claude` in the config's `PATH`.

```bash
PATH=/home/wave-night/.nvm/versions/node/v22.11.0/bin:/opt/claude/bin:/usr/local/bin:/usr/bin:/bin
```

Use absolute, nonempty entries outside the project and its worktrees. The driver checks its executables at
startup. If Node is missing, it prints `missing required executable: node (PATH=...)` and exits with code `2`
without making a model call.

### Permissions

Bubblewrap limits project changes to the project and its worktrees. The wave-method clone, system and tools in `PATH`
are read-only. Home folders, other projects, NAS data, state, reports and the credentials file stay outside the session.

Claude Code runs with its sandbox enabled and the rules in [`night/permissions.json`](night/permissions.json).
It can read, edit, use local Git commands and run the plan checker and offline project check. The rules deny Git push,
fetch and pull, privilege tools, package managers, `curl`, `wget`, `ssh`, WebFetch and WebSearch. Permission bypass is disabled.

After each wave, changes to dependency or CI files such as `package.json`, lockfiles or `.github/workflows/`,
or files matching `GUARD_EXTRA`, park the feature. The driver pushes branches and writes the state and report.

### Queue

Edit the [queue](night/queue.example) by day. List one repository-relative plan folder per line, such as
`plans/<date>-<slug>` or `plans/<date>-<topic>/plan-<K>`. Blank lines and whole-line `#` comments are ignored.
A malformed line stops the night before any call. Changing the config or queue during a night stops its next start.

### Timer

The [example timer](night/wave-night.timer) starts the [service](night/wave-night.service) at 22:00 local time
and two minutes after boot. The driver enforces `START` and `END`. A restart in the same night resumes from
saved state and Git without repeating a finished wave. For cron, use the two entries in the timer comments.
Cron does not load the credentials file, so its wrapper must read the private file and export the credential.

```bash
journalctl -u wave-night.service
```

### First night

1. Run the night tests as `wave-night`. They use a stand-in Claude CLI and make no paid calls. The output names
   any real isolation tests skipped for missing bubblewrap or `socat`.

   ```bash
   cd /opt/wave-method
   python3 -B -m unittest discover -s night/tests -v
   ```

2. Start the service manually as root outside the configured window. The log should say
   `outside the night window ...; nothing launched`.

   ```bash
   systemctl start wave-night.service
   ```

3. Watch the first real run with one short plan and a small `BUDGET_USD`, such as `1.00`. Start the service
   manually inside the window, then read the log and report. The real Claude CLI has yet to be tested under these
   settings. After the first night, enable the timer as root.

   ```bash
   systemctl enable --now wave-night.timer
   ```

### In the morning

The report is saved at `<REPORT_DIR>/<YYYY-MM-DD>.md` using the date the night started. The driver rewrites it at the end of every run, including after a reboot, and prints the same report in the service log.

Read the report sections in order.

- **Needs you** lists parked features and stops. For each parked feature, review its open problems and night re-plan result, then re-plan it by day with `/wave-plan <plan folder>`. **Stops** lists night-wide stops first, then plans that stopped, calls left open and branches not pushed. Fix the cause before continuing.
- **Ready for review** gives each feature's branch, summary, test steps and merge command. Fetch the branches, follow the test steps, then merge each approved feature.
- **Did not start** explains which waves remain and why. Resolve the cause before the next night.
- **Waves that ran** records each call's start and end time, plan, cost and result.

A report with `all queued plans are ready for review` in its title needs no attention. Otherwise, handle the parked features and stops before considering the night complete.

Example excerpt from a report.

```markdown
# Night 2026-12-05: needs attention
- **F1 · First feature** · `plans/2026-12-05-first` — parked at 22:41: still failing after tonight's re-plan (I2)
  - Open problems: I2 — check fails
  - Night re-plan 22:15–22:21 for I1: verified; still open after it: I2
  - Branch: `feat/first/F1-feature-1` · pushed tonight
  - Next: `/wave-plan plans/2026-12-05-first` · `$wave-plan plans/2026-12-05-first`
### F2 · Second feature · `plans/2026-12-05-first`
- Branch: `feat/first/F2-feature-2` · pushed tonight · ready since 2026-12-05 22:30
- The second check now passes.
- How to test:
  1. Open the review.
  2. Run the second check.
- Worth a look: Check the first input.
- Merge: `/wave-run plans/2026-12-05-first merge F2` · `$wave-run plans/2026-12-05-first merge F2`
```

Use your own clone on the machine where you planned the work. Replace `<repo>`, `<slug>`, `<plan folder>` and `<k>` with the values for your clone before running these commands. Run the fetch, tracking fast-forward and feature-ref fetch in this order.

```bash
git fetch origin
git -C ../<repo>.worktrees/<slug>-plan merge --ff-only origin/plan/<slug>
git fetch origin "refs/heads/feat/<slug>/*:refs/heads/feat/<slug>/*"
```

Follow **How to test** for each ready feature. Merge approved features with the report's command, for example `/wave-run <plan folder> merge F<k>`. The placeholders stand for the plan folder and feature number. Then push `main` and the tracking branch so the next night can continue.

```bash
git push origin main plan/<slug>
```

For a parked feature, re-plan it by day with `/wave-plan <plan folder>`, merge and push as above, and leave the plan in the queue. The next night will continue with its new waves.

## Is this another SDLC?

No. A software development life cycle (waterfall, Scrum, Kanban, or an agent framework with "analyst", "architect"
and "developer" roles) answers *what* to build, *who* decides and *when* it ships: requirements, roles, ceremonies,
releases, operations.

wave-method sits one layer lower. It answers a single question: **given a batch of work items that someone has
already chosen, how do AI agents design, slice, execute and merge them without stepping on each other or on you?**
Think of it as an execution protocol — closer to a build scheduler than to a process. It fits inside any SDLC: a
sprint backlog, a set of user stories or a bug list is its input; merged, tested feature commits are its output.

| | SDLC / process frameworks | wave-method |
|---|---|---|
| Scope | the whole life of a product: idea → requirements → design → build → release → operate | one batch of chosen work items: design → build → merge |
| Unit of work | epic, story, sprint | problem → feature → task → wave |
| Who works | people in roles (or agents playing roles) | one strong model designs; cheaper models implement; a coordinator dispatches and records |
| Output | a product increment, a release | merged feature commits on your main branch |
| Artifacts | backlog, specs, boards | a plan folder in `plans/`: README, solutions, one file per wave, problem log |
| Time horizon | weeks to years | minutes to days |
| Decides priorities | yes | no — it takes the list as given |

What it adds compared with "agent, please do these ten things":

- **Design before execution.** A high-tier model writes every design decision (API, algorithm, acceptance tests
  with numbers) into the plan, so tasks are sized for medium-tier models that implement well but design poorly.
- **File-disjoint waves.** Tasks of one wave touch no common file, so they run in parallel in separate git
  worktrees and merge without conflicts.
- **Feature-gated, reviewed merges.** A feature is offered for review only when all of its tasks — possibly
  across several waves — are done and its full check is green, on its own branch that holds no other feature. It
  reaches `main` only when you approve it. Nothing half-wired or unreviewed lands on `main`.
- **Durable, readable state.** Statuses, a problem log and an execution log per wave live in Markdown on a
  tracking branch. A fresh session reads only what it needs; finished waves are never re-read.
- **Model-tier routing.** Every task is `low`, `medium` or `high`; it never runs below its tier. Each task prompt
  starts with its required tier, so a weaker model given it by mistake stops instead of doing the work, and the
  coordinator merges a task only when its commits name a model of its tier.
- **A closed problem loop.** Whatever a subagent could not check, or found broken, becomes a problem entry that
  the next planning run turns into fix tasks.

## How it works

![Full workflow: triage, plan, review, run waves in worktrees, feature gate, your review, merge, re-plan loop](docs/images/workflow-full.svg)

| Skill | Role | Recommended model |
|---|---|---|
| `wave-triage` | Splits a long list (up to 40–80 problems) into parts that fit one plan each: clarifies once, locates each problem in the code, judges difficulty, finds dependencies. Clusters large lists and runs one read-only subagent per cluster. | high (Opus-class) |
| `wave-plan` | Designs the solutions and slices them into features, tasks and waves with ready-to-paste task prompts. Also re-plans open problems of an existing plan. | high (Opus-class) |
| `wave-run` | Executes one wave: worktrees, subagents, merges, checks, statuses; offers each finished feature for review and merges the ones you approve into `main`; archive. | medium |
| `wave-status` | Read-only report: status and task progress of every feature first, then running waves, blocked features and why, leftovers, the next command. | low |

Key terms:

| Term | Meaning |
|---|---|
| problem `P<n>` | one item of your list |
| feature `F<n>` | the smallest set of changes that makes sense on `main` on its own; the unit that gets reviewed and merged, on its own branch `feat/<plan>/<feature>` |
| task `A`, `B`, … | one prompt for one subagent, with an exact list of files it may change |
| wave | tasks that can run at the same time (no shared files); only a scheduling unit |
| tiers | `low` (Haiku-class), `medium` (Sonnet-class / GPT), `high` (Opus-class) |
| tracking branch | `plan/<slug>`: the only place where plan status is committed |

A plan folder looks like this:

```
plans/2026-11-02-csv-export/
  README.md          features, waves, tasks, statuses (≤ 150 lines)
  solutions/         one design file per medium/high problem, lite.md for low ones
  waves/w01.md       task table, full prompts; later its execution log
  problems.md        open problem entries only (created on the first one)
  history.md         re-plan notes (created on the first re-plan)
```

Finished plans move to `plans/archive/`.

## Requirements

- **Git** with `worktree` support, and a main branch called `main` or `master`.
- **Claude Code** (plugin, or skills in `.claude/skills/`) and/or **OpenAI Codex** (skills discovered in `.agents/skills/`).
  Subagents with a choice of model work best; without them the skills degrade to "one task per fresh session"
  (task mode).
- **Python 3.9+** (optional) for the status-check script `wave-plan/scripts/status_check.py`; without Python the
  same check is done by reading.
- A **check command** for your project (build + tests). Every task prompt names it; merges depend on it.
- Linux, Bash and the tools in [Night runs on Linux](#night-runs-on-linux) for night runs only. The skills are cross-platform.

## When to use it

- You have **several related or unrelated changes** (roughly 3–40 items) and want them done in parallel without
  merge chaos.
- The work is **implementation-heavy**: once designed, it can be done by a medium-tier model.
- You want a **reviewable plan** before any code changes, and an **audit trail** afterwards.
- You run **long sessions across days or machines** and need state that survives the chat.
- You mix **vendors or model tiers** and want cheap models to do the bulk of the work safely.

## When not to use it

- **One small change.** Ask the agent directly; the plan costs more than the change.
- **Exploration or research** with no clear target. Design cannot be fixed upfront, so the plan would be guesswork.
- **Everything touches the same file.** Waves need file-disjoint tasks; a single hot file serialises everything.
- **No reliable check command.** Merges are gated on build + tests; without them the gate means little.
- **You cannot let an agent create branches and worktrees** in your repository.
- **Prioritisation, roadmap or release management.** wave-method executes a given list; it does not decide what
  is worth building.

## Safety rules

The skills follow these rules on every run:

- Nothing is ever committed directly on `main`; it only receives `merge --no-ff` of complete features you
  approved and of the plan's tracking branch.
- A feature is never merged without your approval of that feature: an answer in the `wave-run` session
  (`merge F1`), `/wave-run <plan> merge F1`, or your own `git merge` of its branch.
- Your uncommitted work in the main checkout is never staged, unstaged, stashed or reset. If it blocks a merge (a
  staged change, or an edit to a file the feature also changes), the skill tells you why and waits, or leaves the
  feature for a later `/wave-run <plan> merge <F-ID>`.
- The skills never push. The night driver pushes only the plans' tracking and feature branches, never `main`.
- A task never runs on a model below its tier.
- A wave in progress is a lock: no re-plan or second wave of the same plan starts until it finishes.
- Every stop prints a stop code and the next command.

## Customising

| What | Where |
|---|---|
| Models per tier | `wave-plan/layout.md`, "Model tiers" (or a `Models:` line in one plan's README) |
| Difficulty scale and the size of one plan | `wave-triage/difficulty.md` |
| Plan layout, statuses, reading rules, Markdown rules | `wave-plan/layout.md` (single source of truth) |
| File templates | `wave-plan/templates.md` |
| Language | the skills talk in the language you write in; everything written to the repository is English, always (a non-English doc a task changes is translated) |

Your project's own rules (for example an `AGENTS.md` or `CLAUDE.md` with coding conventions) keep working: the
agents load them as usual, and the planner takes them into account when it writes the task prompts.

## Limitations

- The night driver runs only on Linux. It has been tested with a stand-in Claude CLI and in WSL. Watch the first night.
- **Experimental.** Tested so far on one Java project with Claude Code and Codex on Windows.
- **Model names** in the tier table are examples; adjust them to the models you have.
- **Codex runs only `low` tasks.** Codex does not tell a session which model it runs on, so a task session there
  cannot pass the tier gate of a `medium` or `high` task (`skills/wave-plan/layout.md`, "Tier gate"); run those from
  Claude Code.
- **Codex links** on Windows are junctions (`.agents/skills/`); git does not keep them, so run the installer again
  after a fresh clone.
- **Cost.** Planning uses a high-tier model and reads code; it pays off for batches, not single edits.
- **Checks are only as good as your tests.** Acceptance criteria in plans are concrete, but the gate is the check
  command you provide.

## Versioning and contributing

The version is written only as a git tag `vMAJOR.MINOR.PATCH`. For each tag the release workflow publishes a
[GitHub release](https://github.com/paramidon/wave-method/releases) with archives and copies the version into
`version` of [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) on `main`; Claude Code offers plugin users an
update when that field changes, so they get releases, not every commit.
[`skills/wave-plan/CHANGELOG.md`](skills/wave-plan/CHANGELOG.md) lists what each release changed.

Issues and pull requests are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE) © 2026 paramidon
