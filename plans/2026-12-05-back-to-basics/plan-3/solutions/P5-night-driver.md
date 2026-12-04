# P5. Run queued plans overnight on Linux

User problem — F1 runs fresh, bounded Claude sessions from Bash, recovers from Git and one night file,
parks repeated failures, and pushes review branches without merging into main.

## Cause and approach

At `c840bb5` the release checks (`.github/workflows/release.yml:38–41`) cover the plan checker and examples.
No service prepares PATH, chooses a second wave or publishes results. The decisions at
`skills/wave-run/SKILL.md:135–170` deliberately apply to one wave. A stop can leave it todo. A parked decision
may have no later start commit. The bounded re-plan (`skills/wave-plan/SKILL.md:89–115`) can return without
a commit. Neither a zero exit nor an English summary proves progress.

Keep scheduling in a short Bash entry point with small sourced helpers. Use only Python's standard library for
JSON, durable file replacement and unittest. Use the plugin and checker beside the script, never versions from
the target project. Borrow the invocation, process limits and scripted Git changes at `abfd0a5^`, especially
`scripts/wavedriver/claude.py:67–103,121–181`, `rails.py:77–129`, `gitstate.py:327–395` and
`scripts/tests/fake_claude.py:27–56,74–121`. Retain no old driver, report parser or second plan parser.
The existing status CLI is the contract. P6 can render the journal and tracking briefs later.

## Interface

Run `bash night/run.sh /absolute/night.conf` as a dedicated unprivileged user. One trusted project clone per
config. Resolve `ROOT` as the physical parent of the directory of `BASH_SOURCE[0]` before changing directory.
`NIGHT=$ROOT/night`, `CHECKER=$ROOT/skills/wave-plan/scripts/status_check.py`,
`WT=$REPO.worktrees`, `STATE=$STATE_DIR/$night.tsv`. Source only the operator's trusted Bash config outside
the writable trees, never a queue, state or project file. No eval. Use quoted argv arrays throughout.

```bash
REPO=/srv/app
QUEUE=/etc/wave-night/queue
STATE_DIR=/var/lib/wave-night/app
PATH=/opt/node/bin:/opt/claude/bin:/usr/local/bin:/usr/bin:/bin
CHECK=(python -m unittest discover)
MODEL=sonnet
REPLAN_MODEL=opus
START=22:00
END=06:00
CALL_SECONDS=3600
MAX_TASKS=3
BUDGET_USD=10.00
GUARD_EXTRA=()
```

The example supplies all fields. Default MAX_TASKS to 3, GUARD_EXTRA to empty, empty BUDGET_USD disables
the dollar cap. Use absolute canonical directories, no empty/relative PATH entries or PATH under either
writable tree. Require separate non-overlapping clone, plugin, queue, config and local state locations,
no symlink aliases or nested mounts in writable roots, no credential files in them. Validate positive
decimal integers for caps, nonempty model names and CHECK array, positive decimal dollars with at most
six fractional digits when present. Keep secrets out of config, state, prompts and argv. Queue is UTF-8,
one repository-relative `plans/<date>-<slug>[/plan-<positive integer>]` per line, in file order. Accept
CRLF, blank lines and whole-line # comments. Reject duplicates, traversal, whitespace within paths, absolute
paths, archived entries, bad components or duplicate resolved slugs. Only lowercase letters, digits and
hyphens in slugs. No silent skipping of malformed lines.

Source `git.sh`, `session.sh` and `state.sh` from NIGHT with no side effects at import. Functions below
receive positional arguments in order. Shared uppercase variables above are set by run.sh. Use `set -uo pipefail`,
explicit return checks including pipelines and command substitutions, diagnostics on stderr, data on stdout.
No dependence on errexit in conditional functions. No new public skill, checker or project API.

## Session boundary (A)

```bash
probe_session()          # no args, verify prerequisites and containment
run_check()              # run CHECK in the box offline
invoke()                 # model prompt seconds remaining_micro_usd_or_dash
```

Use a Linux host with user namespaces, bubblewrap, socat, GNU timeout, a native Claude CLI supporting the
options below, Git and preinstalled check tools. Check the executable versions, `claude --help` flags and
one of ANTHROPIC_API_KEY or CLAUDE_CODE_OAUTH_TOKEN from the service environment. No interactive login.
Use absolute PATH from config even with empty startup environment. Refuse root, unavailable isolation or missing
tools before any model call. Use the sandbox settings in `night/permissions.json` and a separate outer mount
namespace because Claude's Bash sandbox alone does not cover the file tools. References for implementation
are [sandboxing](https://code.claude.com/docs/en/sandboxing) and the
[CLI reference](https://code.claude.com/docs/en/cli-reference). Local `claude --help` reports 2.1.326.
The historical print probes at `abfd0a5^:docs/claude-print-mode.md` verified the plugin prefix and closed stdin.
They did not verify this Linux policy.

1. Wrap even the CLI in `bwrap --die-with-parent --new-session --unshare-pid --unshare-ipc --unshare-uts`.
   Start with an empty root. Mount system runtime directories (/usr, /bin, /sbin, /lib, /lib64 as present,
   only required /etc files for DNS, TLS, users and time zones), trusted PATH tool directories and ROOT read-only at identical paths.
   Avoid broad home mounts. Provide fresh /proc, /dev, private tmpfs /tmp and ephemeral HOME there. Bind only
   REPO and WT read-write at their original paths. Never expose the rest of /etc, host /run, SSH agent, NAS, state, outer
   credentials directory or other projects. Reject paths overlapping private scratch or exposed secrets.
   Protect .git/config, hooks, HEAD and .git/refs/heads with read-only mounts. Pre-create and re-bind
   only its plan, feat and task subdirectories writable. Mount packed-refs read-only if present, so a packed
   main cannot be shadowed by a new loose ref. Disable auto gc, hooks and global/system Git config and
   use a local Git identity. Keep .git/objects, index and worktree metadata writable. Reject alternate Git
   dirs and non-files ref storage. Check the main OID after each call as an independent guard.
   Clear the environment, pass only PATH, HOME, locale, fixed Git controls and the single Claude credential
   to the CLI via inherited environment (never expand credentials into bwrap argv). Run CHECK with no credential
   and `--unshare-net`. Working directory is REPO. Supply python and python3 in the configured PATH.
2. For the CLI keep its API connection. Enforce `sandbox.enabled=true`, `failIfUnavailable=true`,
   `allowUnsandboxedCommands=false`, `autoAllowBashIfSandboxed=false`, empty excludedCommands and network
   allowedDomains, no local binding, no weaker isolation. Disable hooks, updates and external MCP.
   Use `--permission-mode dontAsk` with explicit allow rules for Read, Glob, Grep, Edit, Write, Agent, Skill,
   ordinary inspection commands, Git and the exact configured check executable/arguments. Generate the check
   rule as JSON data, reject rule metacharacters. Deny sudo, su, privilege wrappers, apt/apt-get, dpkg, dnf,
   yum, apk, pacman, brew, pip/pip3, python/python3 -m pip, uv, npm, npx, pnpm, yarn, corepack, cargo install,
   gem install, go install, curl, wget, ssh, scp, Git push/fetch/pull, WebFetch and WebSearch. Include bare
   and argument forms. Denies win over CHECK. No general Bash grant, permission bypass or unsandboxed retry.
   Command rules are a tool policy, not a proof against arbitrary hostile code. Require trusted projects,
   offline checks and a dedicated account with no sudo rights or NAS write permission. Do not admit arbitrary
   project settings. No network access for agent commands, even via an interpreter.
3. `probe_session` runs a non-billable version probe inside the box, verifies the target plus WT are writable,
   the clone and an outside sentinel are not writable, Git can read main, and nested sandbox prerequisites
   work. Use only disposable probe files. Check for supported settings on the deployed CLI. An unsupported
   sandbox must fail closed. Test real mounts on Linux separately from argv tests with doubles.
4. In a fresh process use `claude -p "$prompt" --model "$model" --output-format json --plugin-dir "$ROOT"`,
   `--setting-sources user --strict-mcp-config --settings "$json" --add-dir "$WT" "$ROOT"` with the mode
   above, empty ephemeral user settings and stdin from /dev/null. ROOT remains mounted read-only.
   Never resume a session. Set `--max-budget-usd` to remaining microdollars formatted as dollars when enabled.
   Use GNU `timeout -k 5s` around bwrap without foreground mode, with the smaller of the call cap and remaining
   seconds. Killing the namespace supervisor must terminate children too. Bound checks and probes as well.
5. `invoke` outputs exactly one TSV row `kind cost_micro_or_dash`, one tab, returns 0 for a classified attempt,
   nonzero for an internal failure. Use `python3 -I night/result.py` by absolute path with exit code as argument
   and captured stdout on stdin. Parse the JSON object or last result event, never the report. Require exit 0,
   subtype success, is_error false and no permission denials for `ok`. Map timeout 124/137 to `timeout`,
   auth/401, 429/529, usage or budget exhaustion to `limit`, all other transport, denial or malformed responses
   to `error`. Parse total_cost_usd as finite nonnegative Decimal, round up to microdollars. Missing or invalid
   cost is `-`. Keep diagnostics private and bounded. Never log credentials or raw model text.

## Git and publication (B)

```bash
sync_main()              # fetch once, set MAIN_OID and PUSH_URL
sync_plan()              # folder, set SLUG TRACK PLAN_DIR
feature_heads()          # slug -> sorted TSV feature ID, full local ref, OID
guard_features()         # slug -> TSV feature ID, offending commit, escaped path
publish()                # slug -> push admitted refs, return nonzero on any failure
```

1. Use a dedicated standard clone on main with a clean index and worktree, no unfinished Git operation.
   Require one trusted origin, pin its single push URL before calls, disable prompts, hooks, followTags,
   mirror pushes, submodule recursion and automatic maintenance. Bound network operations with timeout
   (60 s per operation). Fetch origin heads into remote-tracking refs once, no tags. Require origin/main.
   Equal is a no-op, behind advances via `git merge --ff-only` in its checkout, ahead or divergent main is a
   global stop. Capture MAIN_OID after synchronization. Never merge local work into main or push main.
2. Read `--outcome` on the plan on main for its slug. Verify the same path and slug on the tracking branch.
   Sync `plan/<slug>` and the union of local and freshly fetched `feat/<slug>/F<number>-<slug>` heads.
   Validate ref format and require unique IDs belonging to that plan. No task branches. Create missing locals
   from fetched tips, seed a missing tracking branch from main if absent on both sides. Preserve local-only
   and ahead plan/feature work for restart and final push. If both sides exist require ancestry in at least
   one direction. A divergent pair, unexpected worktree, dirty checkout, lock or missing plan stops just that
   plan and excludes it from publication. Inspect `git worktree list --porcelain -z`. Never move a checked-out
   branch behind its worktree. Fast-forward there with `merge --ff-only` or use `update-ref ref new old`
   for unclaimed refs. Attach tracking at `$WT/$SLUG-plan` if absent. TRACK names this clean checkout and
   PLAN_DIR its plan folder. Follow `skills/wave-run/SKILL.md:176–178,215–229`. Leave existing worktrees.
3. Require a clean tracking checkout at its branch tip before reading status. On every return, including
   errors and recovery, compare main, tracking and feature heads to the saved snapshot. Reject rewinds,
   changed main, changed Git configuration, unexpected refs and edits outside the plan in tracking commits.
   Check task refs only for safety, never publish them. Main/config compromise halts all further execution
   and publication. Treat a detected active wave as belonging to another session. Never clear its lock.
4. After each wave and at recovery scan every current feature relative to MAIN_OID. Use NUL-delimited
   `git diff --name-only --no-renames -z MAIN_OID...tip` plus changed paths of non-merge commits in
   `MAIN_OID..tip` (including reverted changes). Detect deletions, both ends of renames and merge resolutions.
   Match any depth, case-insensitive, by basename for package.json, package-lock.json, npm-shrinkwrap.json,
   yarn.lock, pnpm-lock.yaml, bun.lock*, requirements*.txt, pyproject.toml, setup.py, setup.cfg, Pipfile*,
   poetry.lock, uv.lock, Cargo.toml, Cargo.lock, go.mod, go.sum, pom.xml, build.gradle*, *.csproj, *.sln,
   packages.lock.json, Gemfile*, composer.json/lock, Dockerfile*, .gitlab-ci.yml, Jenkinsfile, azure-pipelines.yml
   and by component for .github/workflows, .github/actions, .circleci, .buildkite. Add operator GUARD_EXTRA
   shell globs against the full path. Quote path data for logs. A match parks that feature immediately,
   including one just marked review. Never auto-revert project files. A scan error is a stop, never a clean scan.
5. Finalize once on normal, deadline, budget or recoverable stop. For each successfully synced slug revalidate
   branch identity, unchanged MAIN_OID and saved trusted destination. Enumerate tracking and matching feature
   refs again (including new and parked branches for inspection). Push one explicit fully qualified
   `refs/heads/...:refs/heads/...` at a time to the pinned origin destination without force, wildcard, tags,
   deletions or implicit refspecs. Record each result, continue with other safe refs on failure. Exclude unsafe
   plans, running waves and invalid re-plan tips. No push from Claude. Retry pending pushes on same-night restart
   without replaying waves. An intervening remote update must survive.

## Journal and selection (C)

```bash
window()                 # epoch -> TSV night YYYY-MM-DD, end epoch, or return 1 outside
load_state()             # validate STATE and rebuild associative maps
record()                 # event folder subject base detail, persist before returning
choose()                 # folder outcome_file -> TSV action, subject, detail
```

Use local civil time from GNU date. START inclusive, END exclusive, exact HH:MM, equal invalid. For 22:00–06:00
at 01:00 use yesterday's date and today's 06:00. Construct dates by calendar day, reject invalid conversions.
Only the start date identifies a night. Hold a nonblocking `flock` on the repository's common Git directory
(file descriptor opened for reading, held by parent for the entire run including pushes). Use umask 077.
Close the lock descriptor in spawned sessions. Keep state on local disk outside the writable trees. No lock tied to the state inode, which is replaced.

Use one UTF-8 TSV event file per night. Each row has exactly seven nonempty fields
`v1 epoch event folder subject base detail` separated by tabs. Use `-` for absent fields. Restrict structural
fields to their documented tokens, encode tabs, CR, LF and percent in detail as %09, %0D, %0A, %25, never
source records. Save via `python3 -I` and a stdlib helper taking the state path and one row on stdin,
writing existing bytes plus the row to a same-directory private temp file, fsync, os.replace and fsync the
parent. Use a terminating LF on each record. Refuse malformed, truncated, foreign or inconsistent state. Rebuild maps from disk, no second
persistent cursor. A write failure forbids another call. Keep an ordered log on stdout/stderr for the service.

| Event | Subject | Base | Detail and effect |
|---|---|---|---|
| init | night date | initial main OID | canonical REPO and queue/config fingerprint, refuse mid-night substitution |
| begin-wave / begin-replan | N / F-ID | tracking OID | remaining microdollars or dash, feature heads and entry IDs before launch. Re-plan consumes its slot now |
| cost | same | same | actual microdollars or dash, at most once for the pending call |
| park | F-ID | tracking OID | entry IDs and reason, persist before selecting again |
| end-wave / end-replan | N / F-ID | original tracking OID | resulting OID, transport kind, stop code or verified result and entry IDs, closes pending call |
| stop / finish / skip | wave or dash | tip or dash | cause, terminal for that folder tonight |
| push | full ref | sent OID | ok or failure detail |
| halt | dash | dash | night-wide reason, no more calls |

Use `-` as folder for global events. Canonicalize map keys by folder plus subject. Use Bash associative arrays
`TRIED[folder,F]`, `PARKED[folder,F]` (reason), `TERMINAL[folder]`, scalar `SPENT` in microdollars,
`HALT` and one `PENDING` (original begin row or empty). Record updates memory too. Persist the terminal cause
in end detail before closing a stopped attempt so a crash between end and stop cannot lose it. Store timings
and causes for P6. Never commit state. Temporary status and capture files are private and disposable.

Parse `--outcome` as literal tabs with `read -r`, validating record counts, numeric IDs, feature references,
status words, a single plan and final next. See `skills/wave-plan/scripts/status_check.py:236–261`.
Return exactly one triple per decision, missing values `-`, no shell code. Apply in order after reconciling
any pending call and recording protections.

1. A terminal plan stays terminal. A wave active, an unresolved recorded stop (including on todo), a failed
   wave needing a person, an unowned open entry or a malformed result yields `stop N reason`. Check this
   before interpreting next. Ignore a historical stop superseded by a successful rerun as the checker does.
2. Union Git parked rows with local PARKED. For each unparked owner of `entry ... open` in numeric F order
   return `replan F ids` if untried or `park F ids` otherwise. Process all entries of that owner together.
   Planned entries refer to scheduled fixes and are never themselves a reason to re-plan. A new open failure
   after a planned fix consumes no second attempt. Ignore parked owners. Treat shared open entries that
   cannot be changed by a single-feature re-plan as a plan stop.
3. Otherwise return `wave N csv_or_dash` for next N with the sorted parked union. If next is dash return
   `finish - review` only for review/done/dropped features, `finish - parked` when the rest are all parked,
   otherwise `stop - incomplete`. A parked decision in state overrides review in Git. Never print a successful
   completion when anything is stopped, skipped, parked or unpublished.

## Driver and recovery (E)

1. Validate config and queue, take the lock before state or Git changes, compute the night, load state, probe
   dependencies, sync main, verify plugin manifest name `wave-method` and checker from ROOT, then run the
   configured check once on the synchronized project before any wave. A missing tool names the executable
   and PATH. A red check stops globally. Outside the window launch nothing. Keep Git operations bounded.
   Reconcile the single pending plan first on restart. Otherwise visit each queued folder in order, skipping
   terminal ones for execution but still considering their safe pushes. Never mark an unsynced plan eligible.
2. For a synced plan run `python3 -I "$CHECKER" "$PLAN_DIR"` and separately `--outcome` with optional
   `--park F1 F2` from state, capturing to a file only on success. Recompute after each decision.
   Call choose. For park, persist then repeat. For wave require `--gate N` with the same parks, only exit
   0 and `ok` admits. Exit 1 preserves every stop code, exit 2 is a checker error. For re-plan use no gate
   but require no active wave, unplanned entries and a clean tracking tree. Check every declared wave file exists inside the plan before accepting output (the checker tolerates a missing file). No parsing translated summaries.
3. Compute `seconds=min(CALL_SECONDS,end-now)` again before every invocation. If nonpositive or the budget is
   exhausted, halt and mark unstarted work skipped with the cause. Save begin before invoking. Use exactly
   `/wave-method:wave-run <folder> <N> unattended` appending ` park F1,F2` only when needed, or
   `/wave-method:wave-plan <folder> replan F1 unattended max <MAX_TASKS>` with REPLAN_MODEL. Always account
   for costs including failures and re-plans. With a cap, unknown cost reserves the entire remainder and
   halts calls. A reported overrun stops immediately. This is a CLI spending limit, not a billing guarantee.
4. Re-read tracking Git state and run guards even on timeout, error or restart. Preserve exact stop codes from
   the requested wave. Require a new descendant tracking tip, requested wave done or problem, no active lock
   and no stop for wave progress. Unchanged tip, missing result, timeout, denial or invalid transition stops
   that plan. Usage/auth limits stop the night. An interrupted active lock always needs a human. Apply guards
   before choosing again, including on the last wave. No attempt is retried in place.
5. For a re-plan require a single new clean child of saved base touching only the plan, unchanged feature refs,
   a green checker, `--replan F1 --base <saved OID> --max-tasks N` exit 0 and new scheduled tasks with the
   selected entries now planned. Use the tracking worktree, never HEAD as the post-call base. Rejection with
   no write on a clean tree (including the skill's own limit stop) parks the owner and continues. If a clean
   isolated child fails the limit check, park and restore the exact base tree by `git revert --no-edit <child>`
   in the tracking checkout only after verifying the single parent, expected branch and unchanged HEAD, scope
   and clean index. Verify tree equality and checker success before continuing. Leave a failed revert or any
   ambiguous/dirty change alone, stop and quarantine that plan from push. A technical failure remains visible
   even if no changes were made. Never reset, clean, delete or overwrite user work.
6. Replay an unmatched begin against its saved OIDs before any fresh selection. If a finished wave or valid
   re-plan is already committed, apply the same guards and close it once. A clean no-change interrupted
   re-plan consumes its slot and parks. A wave without proven progress or an ambiguous recovery stops its
   plan. Never steal an active lock. If cost was not saved and a cap is configured, reserve the balance.
   Repeat idempotent guard/park events safely. Do not repeat finished work after a crash between calls.
   End details with a stop block a second launch even if the following stop row was lost.
7. On signal stop launching, terminate and reap the child group and keep recovery evidence. Finalize safe pushes
   while locked, including after plan stops and night limits. Exit 0 for all review/merged/dropped or a clean
   out-of-window no-op, 1 for attention (park, stop, skip, publish failure), 2 for configuration, preflight,
   lock or global safety errors. Print specific reasons and never claim all done on partial success.

## Fixtures and deployment (D, F)

Use `night/tests/support.py` with `class RepoCase(unittest.TestCase)` exposing `self.repo`, `self.origin`,
`self.conf`, `self.wt`, `self.state_dir`, `self.calls` (Paths), `seed(self, slug, features=2) -> str`
(return queue folder), `script(self, steps)` and `drive(self, **env) -> subprocess.CompletedProcess`.
Temporary local bare origin, working clone, local identity, isolated HOME, no global Git settings, no real
credentials or network. Seed a minimal valid README with one task per feature in consecutive waves, wave
files with Execution and no dependencies, and push main and tracking. Use real checker and Git throughout.
Use an executable fake claude on configured PATH. Steps specify `expect` (full prompt), `writes` (ref to
path/content map), `sleep`, `exit`, `cost`, `subtype`, `denials` and `result` with success defaults. Log argv
and consume exactly one step per -p. Commit via the attached checkout when present, never update its ref
behind it. Fake version/help and tool probes consume none. Double bwrap for deterministic driver tests by
installing a test PATH executable that records flags and launches only the inner test argv. Use a fake local API key and a temporary PATH, never real auth. Put fake scenario and call files under
   WT for doubles, excluded from project Git. No production test switch. Test real isolation separately with no paid call. Use skipUnless for Linux, bash and flock,
allow discovery elsewhere, use `-B` and keep caches out of the checkout.

Provide a systemd system oneshot service running as an unprivileged wave-night user, absolute paths
`/opt/wave-method/night/run.sh` and `/etc/wave-night/night.conf`, credential EnvironmentFile with restricted
permissions, no shell profile, journal output, NoNewPrivileges, KillMode=control-group, unlimited start timeout
(driver enforces window). A timer uses `OnCalendar=*-*-* 22:00:00`, `Persistent=true` and `OnBootSec=2min`
for same-night recovery. A cron comment gives the equivalent invocation with explicit config. Use matching
example paths and note user namespace requirements. Keep the clone-based installation and release contents
unchanged. Add unittest discovery beside `.github/workflows/release.yml:40–41`.

## Acceptance tests

1. A service with empty inherited PATH finds both tools via config. Remove node, break CHECK or disable
   required isolation separately. Each gives a named error, exit 2, zero paid calls. Inspect argv, rule JSON,
   version probes, EOF on stdin and distinct processes. On Linux use a disposable outside sentinel, a write
   through a symlink, read-only plugin and main ref, writable plan/feature refs and a real worktree commit.
   Verify offline check cannot reach a local host listener. Missing namespaces must refuse execution.
2. Synchronize a behind main, checked-out plan and remote-only feature. Preserve ahead work after restart.
   Diverge one plan in a two-plan queue. It receives zero calls and no push, the second finishes. Race a
   remote push and verify no force, other safe pushes continue. Compare bare refs, including unchanged main
   and absence of task branches and tags.
3. At 21:59, 22:00, 01:00 and 06:00 expect outside, inside, same night and outside. Race two runs, only one
   gets the lock. Interrupt between begin and end with a valid commit, with a running lock and with no commit.
   Never repeat a completed wave or re-plan. Reject truncated state. For $1.00 less $0.25 and $0.50 the
   third cap is $0.25. Missing cost with a cap prevents another call.
4. Two plans, first with F1 and F2. Wave 1 opens I1 on F1. Re-plan appends wave 3 after F2's wave 2. Wave 2
   reaches review. Wave 3 fails with new I2. Persist park F1 even without another wave. Next plan reaches
   review. Exactly five calls in order (wave, re-plan, wave, wave, wave), one re-plan, exit 1. Also run the
   success variant (close I1, both in review, exit 0), and the rejection variant (unchanged re-plan, next
   wave carries park F1). Verify ready and parked refs on origin and unchanged local and remote main.
5. A four-new-task re-plan at max 3 fails the real checker. Verify rollback of the isolated child and park.
   A changed lockfile or CI path including a rename parks only its owner, even at review. A planned entry
   never retriggers. Test two simultaneous failures in numeric order and parked-only waves skipped by next.
6. A recorded capability-missing on todo despite a cheerful result, a failed gate, unchanged exit-0 wave,
   nonzero exit, denial and one-second timeout of a 30-second process each stop that plan. No surviving
   child. Continue the second plan when budget and time remain. Auth/usage limit or changed main forbids
   further calls. Verify restart, final pushes, service paths and CI discovery. Never contact a real remote.
