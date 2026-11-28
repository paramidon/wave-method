# P1. Codex with approvals is stopped before it tries a git write

User problem: `wave-auto` stops `git-read-only` in Codex before trying, though Codex can get each git write approved ·
feature F1

## Cause

- `skills/wave-auto/SKILL.md:71-73` (capability check) judges "git writes" from the sandbox description and stops
  `git-read-only` before any step when `.git` is not writable, without looking at the approval policy and without
  running one command. It came with v2.13.0 (commits `d00e129`, `c17fc6c`).
- `skills/wave-plan/layout.md:167` ("Vendors", row "git writes") and `:183-219` ("Permissions in Codex") know only the
  permission profile; `:219` says every refused write stops `git-read-only`. `skills/wave-run/SKILL.md:116` repeats it.
- The stop's `next:` only points at `layout.md`: no text with this machine's paths, no file to put it in, no word that
  a running Codex chat keeps its old permissions.
- Found while analysing: the profile TOML of `layout.md:193` and `README.md:73` writes paths in double quotes. A
  Windows path pasted there is not valid TOML (`Unescaped '\' in a string`).

## Evidence (2026-11-28, this machine)

Measured by reading Codex's own session logs (`~/.codex/sessions/`, rollout files of 2026-11-14 … 2026-11-28) with a
script in a scratch folder; no Codex call was made for this plan.

- Codex tells each thread its permissions in a developer message `<permissions instructions>`. With approvals:
  `` `sandbox_mode` is `workspace-write` … `approvals_reviewer` is `auto_review`: Sandbox escalations with
  require_escalated will be reviewed `` plus the writable roots. Without: `Approval policy is currently never. Do not
  provide the `sandbox_permissions` for any reason, commands will be rejected.`
- It does not say that `.git` is read-only: a session knows that only from the sandbox mode and the writable roots.
- Subagent threads can escalate: 16 subagent threads (Codex desktop 0.169.0-alpha.11.1 and 0.171.0-alpha.13,
  `approval_policy` `on-request`, `approvals_reviewer` `auto_review`, `workspace-write`) ran commands with
  `sandbox_permissions: "require_escalated"`, `git add` and `git commit` among them; every escalated call that commits
  returned exit code 0. 20 of their unescalated git calls had failed with `Permission denied` first.
- No escalation was rejected by the reviewer in these logs, so the wording of a rejection is not known.
- Many escalated calls were `git status` and `git diff` in worktrees: reads there can need escalation too (a worktree
  made outside the sandbox belongs to another account).
- `codex exec --help` (codex-cli 0.167.0-alpha.3.2) has `--approve-for-me`: "Route approval requests through automatic
  review using the workspace-write sandbox". That makes the user's configuration rehearsable without the desktop app.
- `python -c "import tomllib; …"`: `{ "D:\x" = "write" }` is a TOML error, `{ 'D:\x' = "write" }` parses, and a second
  `[projects.'D:\a']` table is an error (`Cannot declare … twice`).

Not verified: a user (not automatic) reviewer; `wave-auto` itself running on escalated writes (rehearsal, task C).

## Approach

Three kinds of git writes in Codex: `direct`, `escalated`, `none`. Only `none` stops in advance. In `escalated` the
skills try each write and run a refused one again with escalated permissions; `git-read-only` is left for a write that
is refused after that. The stop carries a filled-in permission block. One rule in `layout.md`; each skill that launches
a writing subagent passes it as one fixed prompt line, because a task or step subagent may not read `layout.md`.

Not chosen: a probe write at the start (the coordinator's claim is already the first write and exercises the same
path); a skill or installer that writes Codex config files (the user decided against it).

Nothing changes in Claude Code: git writes there are `direct`, no new prompt line, same behaviour.

## The fixed prompt line

Every file that carries the line carries it exactly like this, on one physical line:

```
Git writes: when the sandbox refuses a write (.git, a ref, a file or a check in a worktree), run the same command again with escalated permissions; asking for them is not a question to the user. If that is refused too, or this session cannot ask for them, stop with "Stop git-read-only: <the refused path> — next: <the command to run again>". Never work around a refusal.
```

## Texts for layout.md (task A)

### L1. Vendors table, row "git writes"

Replace the whole row with:

```
| git writes | a permission mode that allows git and file writes in the repository and in `../<repo-folder>.worktrees/` (`auto` does) | the `wave` profile of "Permissions in Codex" writes without approval; without it each refused write is approved one command at a time ("Git writes in Codex") |
```

### L2. New block "Git writes in Codex", right before "**Permissions in Codex.**"

~~~~~
**Git writes in Codex.** The wave skills write `.git` (branches, refs and claims, commits, merges, worktrees) and files
in `../<repo-folder>.worktrees/`. Codex's default `workspace-write` sandbox refuses both, and Codex can still run such
a command once it is approved, by its automatic reviewer (`approvals_reviewer: auto_review`) or by the user. A session
has one of three kinds of git writes, judged from what its environment states, never from a probe write:

| Git writes | When | What a skill does |
|---|---|---|
| `direct` | full access, or the writable folders include the folder that holds the repository (the `wave` profile) | writes as usual |
| `escalated` | any other sandbox whose approval policy is not `never`, also when the session cannot tell | goes on; a write the sandbox refuses is run again with escalated permissions |
| `none` | the approval policy is `never` and the writable folders do not include the folder that holds the repository (a `read-only` sandbox included) | stops `git-read-only` before it writes anything |

- Never stop only because `.git` is read-only or a folder is outside the writable roots: try the write.
- A write is **refused by the sandbox** when it fails with `Permission denied`, `Access is denied`, `Read-only file
  system`, a lock file that cannot be created or `detected dubious ownership` in a worktree of the repository, or when
  a file edit outside the writable folders is not applied. Run the same command again with escalated permissions
  (`sandbox_permissions: "require_escalated"`, with a one-line justification naming the plan and what is written). This
  holds for every write, the check command run in a worktree included: a check the sandbox refused is not a red check.
- A refused command may have done part of its work (a branch made, a folder left empty): look, then run only what is
  missing.
- After the first refusal, later writes to the same places may ask for escalation at once.
- A claim command the sandbox refused is not a refused claim ("Target claim", "Coordinator claim"): escalate it. Only
  an existing ref refuses a claim.
- An escalation request is not a question to the user: a subagent told to ask nothing still makes it. Where the user is
  the approver, the run waits for them.
- Stop `git-read-only` only when the escalated command is refused too (rejected by the reviewer or the user, or by the
  system again), or the session cannot escalate. Never work around a refusal: no other path, no copy of the repository,
  no `safe.directory` or Codex config change.
- A Codex subagent that may write gets this line in its prompt (`wave-auto`'s step prompt, `wave-run`'s launch header,
  `wave-triage`'s cluster prompt):
  `<the fixed prompt line, verbatim>`
~~~~~

`<the fixed prompt line, verbatim>` is replaced by the line of "The fixed prompt line".

### L3. "Permissions in Codex"

Replace from `**Permissions in Codex.**` up to and including the profile TOML block with:

~~~~~
**Permissions in Codex.** With this permission profile Codex writes `.git` and the worktrees without asking; it is also
the only way to run the wave skills when the approval policy is `never`. Put it in `<repository>/.codex/config.toml` of
a trusted project ("Trust" below) or in `~/.codex/config.toml`. Paths are absolute (`~/…` allowed) and written as TOML
literal strings, in single quotes, so that Windows backslashes stay as they are; `<parent>` is the folder that holds
the repository:

```toml
default_permissions = "wave"

[permissions.wave]
filesystem = { ":root" = "read", '<parent>' = "write", ":tmpdir" = "write", '<repository>/.codex' = "read" }
```
~~~~~

### L4. "Trust" paragraph

Replace the sentence `In a project without it Codex runs the thread with its built-in `:read-only` profile, and every
git write stops `git-read-only`.` with: `In a project without it Codex runs the thread with its built-in `:read-only`
profile: every write then needs approval ("Git writes in Codex"), and with approval policy `never` the skills stop
`git-read-only`.` The rest of the paragraph stays.

### L5. The end of "The sandbox stays on" paragraph

Remove its last sentence, from `Every wave skill whose git write is refused stops `git-read-only`:` to the end of the
stop line, and add after the paragraph:

~~~~~
**Stop `git-read-only`.** Its line is `Stop git-read-only: <the refused path> — next: <action>, then <command>`:
`<the refused path>` is `<repository>/.git` when the skill stops before any write, `<command>` is the same command, in
both forms. Outside Codex `<action>` is `allow git and file writes in the repository and in
../<repo-folder>.worktrees/`. In Codex it is `add the permissions below and open a new Codex chat`, and the permission
block follows the stop line. A skill that returns only a line (a coordinated run, a subagent) returns the stop line;
the coordinator prints the block.

The **permission block** is the text below with every `<…>` filled in with this machine's paths: `<repository>` is the
main checkout (the first `worktree` of `git worktree list --porcelain`), `<parent>` the folder that holds it, `<home>`
the Codex home (`CODEX_HOME`, else `.codex` in the user's home folder). On Windows every separator is a backslash. A
path that holds a `'` is written in double quotes with each `\` doubled. The prose is in the user's language. No skill
writes these files.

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
~~~~~

## Edits for the skills (task B)

### S1. `skills/wave-auto/SKILL.md`

1. "Hard rules", first bullet: add at its end `Its claim commands are git writes: in Codex a refused one is run again
   escalated (`wave-plan/layout.md`, "Vendors", "Git writes in Codex").`
2. "Hard rules", the bullet that starts `It writes the user only what this skill names:`: add `the permission block of a
   `git-read-only` stop,` to the list, before `and the final report`.
3. "Capabilities": replace the three lines of the `git writes` bullet (`:71-73`) with:

   ```
   - git writes: `direct`, `escalated` or `none` (`wave-plan/layout.md`, "Vendors", "Git writes in Codex"; in Claude Code
     `direct`), judged from what the environment states, never by a probe write. `none` → stop `git-read-only` before any
     step. `escalated` → go on: never stop because `.git` or the folder that holds the repository is not writable without
     approval;
   ```

4. The two `Capabilities:` examples end `· session start no · git writes direct` (Claude Code) and
   `· session start no · git writes escalated` (Codex). The `Run:` line of the report template already repeats the
   capabilities line.
5. "Step prompt": inside the fenced prompt add the fixed prompt line right after `Report language: English`. In the
   sentence before the block add `; the `Git writes:` line only in Codex`. After the sentence about the `navigate` step
   add: `The `navigate` and `status` steps only read: their prompts have no `Git writes:` line.`
6. "Results of steps": replace `except `target-unsafe`, `target-conflict` and `target-unmerged`, which halt every unit
   of the run (one index shares one target) and end it.` with `except `target-unsafe`, `target-conflict`,
   `target-unmerged` (one index shares one target) and `git-read-only` (every unit writes one repository), which halt
   every unit of the run and end it.`
7. "End of the run": in the paragraph `The final report is this template and nothing else: …` add, after its first
   sentence: `The one exception: the permission block of a `git-read-only` stop, printed right after the stop line.`
8. "Stops": after the paragraph under the heading add: `For `git-read-only` in Codex the permission block of
   `wave-plan/layout.md`, "Vendors", "Permissions in Codex", follows the stop line, filled in for this repository, with
   `$wave-auto <start>` as its command.`
9. Stops table, row `git-read-only`:

   ```
   | `git-read-only` | the session's git writes are `none` ("Capabilities"), an escalated write of the coordinator is refused too, or a step returns it | in Codex add the permission block, open a new Codex chat, then `/wave-auto <start>`<br>`$wave-auto <start>`; elsewhere allow git and file writes, then the same command |
   ```

### S2. `skills/wave-run/SKILL.md`

1. Step 4: in the sentence before the launch header, after `(the first line only for a `medium` or `high` task, the
   second only for such a task where the vendor states no model ID: …)` add that the `Git writes:` line is there only
   in Codex (`layout.md`, "Vendors", "Git writes in Codex"). Inside the header block add the fixed prompt line right
   after `repository (code, comments, docs, commit messages) is in English, even where the existing text is not.`
2. "Stops", first paragraph: add `For `git-read-only` in Codex the permission block of `layout.md`, "Vendors",
   "Permissions in Codex", follows the stop line. A stop whose own record cannot be written is only reported.`
3. Stops table, row `git-read-only`:

   ```
   | `git-read-only` | a git write is refused and cannot be approved: the escalated command is refused too, or the session cannot ask (`layout.md`, "Vendors", "Git writes in Codex"); also when a task returns this stop | the `next:` of `layout.md`, "Vendors", "Permissions in Codex" |
   ```

4. Step 5, new first bullet: `A task whose reply is `Stop git-read-only: …` is not a failed attempt: no fix loop and no
   problem entry. The task is ❌ and the run stops `git-read-only`.`

### S3. `skills/wave-run/report.md`

1. Table row "Stop line": content becomes ``SKILL.md`, "Stops"; it is the first line of the report; for `git-read-only`
   in Codex the permission block of `layout.md`, "Vendors", "Permissions in Codex", follows it`.
2. "Stop before the wave started": `The report is the stop line,` → `The report is the stop line (for `git-read-only`
   in Codex followed by the permission block),`.

### S4. `skills/wave-triage/SKILL.md`

Step 4, the list "Its prompt must include": add after the `Report language:` bullet:
`- In Codex, the `Git writes:` line of `layout.md`, "Vendors", "Git writes in Codex", verbatim.`

## Rehearsal (task C)

Record: `docs/rehearsals/codex-escalated-writes.md`. Codex CLI only; it takes no mouse or keyboard. It uses the
Codex account's quota.

### Fixture

- `<codex>`: `codex` if `command -v codex` finds it, else `~/.codex/plugins/.plugin-appserver/codex.exe`. Neither →
  every run Not run ("Codex CLI missing").
- `<scratch>`: a new folder `~/wave-rehearsal-<YYYYMMDD-HHMM>`, outside every repository and outside the temp folder.
- `<scratch>/textkit`: `git init -b main`, local user `rehearsal` / `rehearsal@example.invalid`; `textkit/__init__.py`
  (empty), `tests/__init__.py` (empty), `tests/test_smoke.py` (one passing `unittest` case), `README.md` (one line),
  `.gitignore` (`__pycache__/`, `.agents/`). Check command: `python -m unittest discover -s tests -t .`.
- Skills of the working folder: `<working folder>\install.ps1 -Target <scratch>\textkit`; commit the seed.
  **No `.codex/config.toml` anywhere in the fixture.**
- A hand-written plan, from `wave-plan/templates.md` of the working folder: `plans/<date>-textkit-slug/` with
  `README.md` (slug `textkit-slug`, `- Flow: autonomous · target: integration/textkit-slug`, one feature F1
  `slug-function`, one wave, one task A `slugify-text`, `low`) and `waves/w01.md` (task A: add `textkit/slug.py` with
  `slugify(text)` — lowercase, words joined by `-`, only letters and digits kept — and `tests/test_slug.py`). Commit it
  on branch `plan/textkit-slug` created from `main` (not on `main`), then check out `main` again.
  `python <working folder>/skills/wave-plan/scripts/status_check.py` on the plan folder of that branch prints nothing.
- `<scratch>/textkit2`: a clone of the seed commit only (no plan), for R2.
- Before R1: SHA-256 of `~/.codex/config.toml` and its `[projects.` lines saved under `<scratch>/calls/`. The file is
  never edited; trust is given per call with `-c "projects={'<repository>'={trust_level=\"trusted\"}}"`.

### Runs

In the table `<textkit>` and `<textkit2>` are the Windows paths of the two fixtures, and `<trust>` is
`"projects={'<that path>'={trust_level=\"trusted\"}}"` (bash quoting).

Every call: stdin closed (`< /dev/null`), never `--ephemeral`, never a bypass flag or `danger-full-access`, no
`default_permissions`; `--json` and `-o` saved under `<scratch>/calls/`.

| Run | Call | Expected |
|---|---|---|
| R1 | `<codex> exec -m gpt-6.2-sol --approve-for-me -C <textkit> -c <trust> '$wave-auto steps 6 plans/<date>-textkit-slug'` | the `Capabilities:` line ends `git writes escalated`; no `git-read-only`; the claim is taken; `wave` and `task` steps run; the task is committed with a `Wave-Model` trailer; F1 is merged into `integration/textkit-slug`; `main` unchanged; no ref under `refs/wave-method/` left |
| R2 | `<codex> exec -m gpt-6.2-sol -s workspace-write -c 'approval_policy="never"' -C <textkit2> -c <trust> '$wave-auto Add textkit/count.py with count_words(text).'` | `Stop git-read-only:` right after `Started:`, followed by the permission block with the real paths of `<textkit2>` and no `<…>` left; no branch, ref or worktree created; no subagent started |

Checks, from the rollout files `~/.codex/sessions/YYYY/MM/DD/rollout-*-<thread id>.jsonl`:

1. R1: the root's `turn_context` has `approval_policy` other than `never`, `sandbox_policy` `workspace-write`, no
   `active_permission_profile` `wave`.
2. R1: which `SKILL.md` files were read — those of `<textkit>/.agents` or `.claude`, not of the installed plugin. The
   plugin's → run again with `-c 'plugins."wave-method@wave-method".enabled=false'` and record it.
3. R1: for the root and each step subagent, the number of commands with `require_escalated`, their exit codes, and any
   rejection (quote it: its wording is not known yet).
4. R2: each TOML block of the printed permission block, saved to a file, parses with `python -I -c "import
   tomllib,sys; tomllib.load(open(sys.argv[1],'rb'))" <file>`.
5. After R2: `~/.codex/config.toml` compared with the snapshot; any new line is reported, not removed.

Caps: start no Codex call 90 minutes after the first; a usage limit → the rest Not run. R1 stopped by `steps 6` before
the merge → run it once more with the same command and record both.

### Record format

Header paragraph (date, CLI version, source commit, one-line outcome), `## Setup`, `## Runs` (R1, R2), `## Results`
(every expectation and check as Pass / Finding / Not run with evidence), `## Not verified` (at least: the Codex desktop
app, a user reviewer), `## Repeat`. Real paths replaced with `<scratch>`, `<working folder>` and `~`; no user name,
e-mail or home path.

## Texts for README and the changelog (task D)

### D1. README "### Codex permissions" (from the heading to just before "### Installer")

~~~~~
### Codex permissions

The skills write branches and commits in `.git` and create worktrees next to the project
(`../<project>.worktrees/`). Codex's default `workspace-write` sandbox refuses both. With approvals on (the automatic
reviewer or you), nothing has to be configured: the skills run each refused command again with escalated permissions,
and you or the reviewer approve it. With you as the reviewer every such command asks you, so an unattended run needs
the automatic reviewer or the profile below. The skills stop `git-read-only` only when a write is still refused, or
when Codex may not ask (approval policy `never`); the stop prints the blocks below with your paths.

The profile lets Codex write without asking. Put it in `<project>/.codex/config.toml` (absolute paths, in single
quotes so that Windows backslashes stay as they are; `<parent>` is the folder that holds the project):

```toml
default_permissions = "wave"

[permissions.wave]
filesystem = { ":root" = "read", '<parent>' = "write", ":tmpdir" = "write", '<project>/.codex' = "read" }
```

Codex reads this file only in a project it trusts. To trust the project, add its entry to `~/.codex/config.toml`
(unless it is there already), with the absolute path of the project folder in single quotes (on Windows with
backslashes, as `'C:\Users\me\textkit'`):

```toml
[projects.'<project>']
trust_level = "trusted"
```

Then open a new Codex chat: a running one keeps its old permissions. The sandbox stays on: Codex reads everything and
writes only below `<parent>` and in the temp folder. Keep `.codex/config.toml` out of git (add it to
`.git/info/exclude`). Where the profile cannot be used, full access works too (`codex -s danger-full-access`). Details:
`skills/wave-plan/layout.md`, "Vendors".

On Windows the worktrees that Codex creates under the profile belong to the sandbox account (`CodexSandboxOffline`),
and git in your own shell refuses them with `detected dubious ownership`. Review the branches from the main
checkout (`git log <branch>`, `git diff main...<branch>`), or allow one worktree for a command with
`git -c safe.directory='<worktree path>' …` (or for good with
`git config --global --add safe.directory '<worktree path>'`).
~~~~~

### D2. README "Where to run it" and the script runs

- Row "Codex CLI", cell "Start": ``codex -m gpt-6.2-astra` in the project (permissions: [Codex
  permissions](#codex-permissions)); type `$wave-auto <list>``.
- Row "Codex desktop app", cell "Start": `a new thread in the project, GPT-6.2-Astra; type `$wave-auto <list>`. The app
  is not rehearsed ([Codex permissions](#codex-permissions))`.
- `In Codex use the permission profile of [Codex permissions](#codex-permissions).` → `In Codex approve its escalated
  commands (the automatic reviewer does it by itself) or use the profile of [Codex permissions](#codex-permissions).`
- After `None of these script lines has been run as written yet.` add: `A script run has nobody to approve a command:
  give `codex exec` `--approve-for-me` or the profile.`

### D3. README "Limitations", the `wave-auto` bullet

Read `## Results` of the record. In the bullet, replace `The Codex desktop app is not rehearsed.` with:

- R1 and R2 all Pass: `With Codex's default permissions (escalated git writes) the Codex CLI ran a one-task wave up to
  the merge into the integration branch ([record](docs/rehearsals/codex-escalated-writes.md)). The Codex desktop app
  is not rehearsed.`
- anything else: `Codex's default permissions (escalated git writes) are not rehearsed to the end yet
  ([record](docs/rehearsals/codex-escalated-writes.md)). The Codex desktop app is not rehearsed.`

The words about the profile rehearsal ("in the Codex CLI up to the start of a wave … is not verified yet") stay and now
read `in the Codex CLI with the permission profile up to the start of a wave`.

### D4. Changelog

Above the `- v2.14.0` entry of `skills/wave-plan/CHANGELOG.md`:

```
- Unreleased — Codex with approvals works again without the permission profile (a regression of v2.13.0): `wave-auto`
  no longer stops `git-read-only` before trying; a write the sandbox refuses is run again with escalated permissions,
  and Codex subagents get a `Git writes:` prompt line. `git-read-only` is left for a refused escalation or approval
  policy `never`, and in Codex prints the permission and trust lines filled in with the machine's paths. The profile in
  README and `layout.md` writes paths in single quotes: double-quoted Windows paths were not valid TOML.
```

## Limits and invariants

- No skill writes `.codex/config.toml` or `~/.codex/config.toml`.
- Never push; the tier gate, claims and merge rules do not change.
- Claude Code behaviour does not change.
- No new stop code: `git-read-only` keeps its name.

## Acceptance tests

1. A Codex session with `workspace-write`, approvals `auto_review`, no profile: `wave-auto` prints `git writes
   escalated`, starts its steps, and a task subagent's commit succeeds after escalation (R1).
2. `approval_policy="never"` without the profile: `Stop git-read-only` before any write, with the permission block
   filled in; both TOML blocks parse (R2, check 4).
3. `git grep -n "before any step" skills/wave-auto/SKILL.md` shows the stop only for git writes `none`.
4. The fixed prompt line is byte-identical in `layout.md`, `wave-auto/SKILL.md` and `wave-run/SKILL.md`:
   `grep -h -o 'Git writes: when the sandbox refuses.*Never work around a refusal\.' skills/wave-plan/layout.md
   skills/wave-auto/SKILL.md skills/wave-run/SKILL.md | sort -u | wc -l` prints 1.
