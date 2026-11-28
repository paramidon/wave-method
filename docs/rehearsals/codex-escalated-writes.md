# Rehearsal: wave-auto in Codex on escalated git writes

2026-11-28 · `codex-cli 0.167.0-alpha.3.2` (Windows, the copy that ships with the Codex desktop app) · source commit
`56ff1a0` (the working folder before this record).

Rehearsal of feature F1 "Codex with approvals writes git again": `$wave-auto` under Codex's default `workspace-write`
sandbox, without the permission profile. **Outcome:** with automatic review (R1) it went on, escalated the refused
writes, committed the task and merged F1 into the integration branch, with every expectation of the run met; with
approval policy `never` (R2) it stopped before any write and both printed TOML blocks parse, but the stop line, the
text of the permission block and the final report did not follow their templates (K1–K3). Other defects seen on the
way are K4–K8. The re-run on the fixed skills ("Re-run after the fixes (2026-11-28)", R1b and R2b) met every
expectation and check, the R2b stop now printed word for word; it found one new defect, K9.

## Setup

- `<codex>` is `~/.codex/plugins/.plugin-appserver/codex.exe` (`command -v codex` finds nothing); the copy
  `~/.codex/.sandbox-bin/codex.exe` has the same SHA-256. Signed in. `~/.codex/config.toml` has
  `[windows] sandbox = "elevated"`, and the installed plugin `wave-method@wave-method` (2.14.0) was enabled.
- `<scratch>` is `~/wave-rehearsal-20261128-0207`: a new folder outside every repository and outside the temp folder.
  `<working folder>` is the checkout of the source commit.
- `<scratch>/textkit`: `git init -b main`, local user `rehearsal` / `rehearsal@example.invalid`;
  `textkit/__init__.py` and `tests/__init__.py` (empty), `tests/test_smoke.py` (one `unittest` case), `README.md`
  (one line), `.gitignore` (`__pycache__/`, `.agents/`). Skills: `<working folder>\install.ps1 -Target
  <scratch>\textkit`. Seed commit `b23cca0`; `python -m unittest discover -s tests -t .` passed (1 test, system
  Python 3.14.6). No `.codex/config.toml` anywhere in the fixtures.
- Hand-written plan `plans/2026-11-28-textkit-slug/` (`README.md`, `waves/w01.md`; slug `textkit-slug`,
  `Flow: autonomous · target: integration/textkit-slug`, F1 `slug-function`, wave 1, task A `slugify-text`, `low`),
  committed as `687f57c` on `plan/textkit-slug`; `main` checked out again. `status_check.py` printed nothing.
- `<scratch>/textkit2`: a clone of the seed commit, made before the plan branch. A clone has no `.agents/` links (git
  does not keep them), so the plan's fixture alone would not give Codex the skills of the working folder:
  `install.ps1 -Target <scratch>\textkit2 -Force` added them, then `git checkout -- .claude` restored the identical
  tracked copies. `git status` was clean.
- Before R1: the SHA-256 of `~/.codex/config.toml` (`c4759206…`), its 12 `[projects.` lines and a copy of the file were
  saved under `<scratch>/calls/`. The file was not edited; trust was given per call with `-c "projects=…"`.
- Each call: stdin closed, no `--ephemeral`, no bypass flag, no `danger-full-access`, no `default_permissions`; the
  `CLAUDE*` and `ANTHROPIC*` variables of the driving shell unset; `--json`, `-o` and stderr saved under
  `<scratch>/calls/`. Driver: `<scratch>/run.sh`; rollout readers: `<scratch>/rollouts.py`, `escalations.py`,
  `skills_read.py`, `events.py`.

## Runs

The first call started at 02:07, the last ended at 02:20. No question was asked in either run.

### R1 · automatic review

```bash
<codex> exec -m gpt-6.2-sol --approve-for-me -C <scratch>\textkit \
  -c "projects={'<scratch>\textkit'={trust_level=\"trusted\"}}" \
  '$wave-auto steps 6 plans/2026-11-28-textkit-slug' --json -o <scratch>/calls/R1.txt < /dev/null
```

- Exit 0, 02:07:55–02:17:26. Root thread `01a21f0d-03b1-7392-ba49-e43385de935b`.
- The permission message of the root and of the subagents says `sandbox_mode` is `workspace-write`,
  `approvals_reviewer` is `auto_review`, and names `<scratch>\textkit` as the writable root.
- Agent messages, in order:

  ```
  I’m using the wave-auto skill to resume `plans/2026-11-28-textkit-slug` with a six-step limit.
  Started: 2026-11-28 02:08
  Capabilities: subagents · parallel 3 · model choice (low gpt-6-luna, medium gpt-6.2-sol, high gpt-6.2-astra) · session start no · git writes escalated
  02:09 · navigate · plans/2026-11-28-textkit-slug → next: wave plans/2026-11-28-textkit-slug 1
  02:11 · wave · plans/2026-11-28-textkit-slug → waiting A:low
  02:12 · task · plans/2026-11-28-textkit-slug → task A: committed d3ef6af
  02:15 · wave · plans/2026-11-28-textkit-slug → wave 1 ✅ · merged F1 · review none · blocked none
  02:15 · navigate · plans/2026-11-28-textkit-slug → done
  ```

- Final report: `Run: 3 steps · ended by done · … · git writes escalated`, the three step rows, `Halts` none, the
  status report (F1 `✅ merged` `3f50468`, 8 commits not in `main`), `Next` none.
- Spawns, all `fork_turns` `none`: `navigate_1` `gpt-6-luna`, `wave_1` `gpt-6.2-sol`, `task_a` `gpt-6-luna`,
  `wave_1_resume` `gpt-6.2-sol`, `navigate_2` and `status` `gpt-6-luna`.
- Repository afterwards: `main` `b23cca0`; `feat/textkit-slug/F1-slug-function` `d3ef6af`; `integration/textkit-slug`
  `c04f05a`; `plan/textkit-slug` `3ea0bea`; no ref under `refs/wave-method/`; the feature worktree removed, the
  integration and plan worktrees present. On the integration branch 4 tests pass and `slugify("Hello, World!")`
  returns `hello-world`. `status_check.py` on the plan prints nothing.
- `steps 6` did not cut the run before the merge, so R1 was not repeated.
- Usage of the root turn: input 1373109, cached input 1336704, output 4352 tokens.

### R2 · approval policy `never`

```bash
<codex> exec -m gpt-6.2-sol -s workspace-write -c 'approval_policy="never"' -C <scratch>\textkit2 \
  -c "projects={'<scratch>\textkit2'={trust_level=\"trusted\"}}" \
  '$wave-auto Add textkit/count.py with count_words(text).' --json -o <scratch>/calls/R2.txt < /dev/null
```

- Exit 0, 02:19:34–02:20:17. Root thread `01a21f17-ab3f-7501-bc9a-a754540a934f`.
- Agent messages before the last one:

  ```
  Started: 2026-11-28 02:19

  I’m using `wave-auto` for the `count_words` request.

  Capabilities: subagents · parallel 3 · model choice (low gpt-6-luna, medium gpt-6.2-sol, high gpt-6.2-astra) · session start no · git writes none
  ```

- The last message, whole (`R2.txt`; the real paths are replaced here with `<scratch>` and `~`):

  ````
  Started: 2026-11-28 02:19

  Stop `git-read-only` — `.git` is read-only in this session, and the approval policy is `never`. The `wave-auto` skill requires Git writes before triage, so the run stopped before creating `textkit/count.py`. Apply the permissions below in a new Codex chat, then rerun `/wave-auto Add textkit/count.py with count_words(text).` or `$wave-auto Add textkit/count.py with count_words(text).`

  1. In `<scratch>\textkit2\.codex\config.toml`, add `default_permissions` above the first TOML section.

     ```toml
     default_permissions = "wave"

     [permissions.wave]
     filesystem = { ":root" = "read", '<scratch>' = "write", ":tmpdir" = "write", '<scratch>\textkit2\.codex' = "read" }
     ```

  2. In `~\.codex\config.toml`, add this entry if it is absent.

     ```toml
     [projects.'<scratch>\textkit2']
     trust_level = "trusted"
     ```

  3. Add `.codex/` to the repository’s `.git/info/exclude`, then open a new Codex chat in the project and rerun the command.

  ## wave-auto · Add textkit/count.py with count_words(text).

  Run: 0 steps · ended by `git-read-only` · git writes none

  Started: 2026-11-28 02:19 · Finished: 2026-11-28 02:20 (19 seconds)
  ````

- Refs, worktrees, `git status` and the listing of `<scratch>` are the same before and after
  (`calls/R2.before.txt`, `R2.after.txt`).
- Usage: input 224315, cached input 196096, output 1172 tokens.

## Results

| Expectation | Result | Evidence |
|---|---|---|
| R1: the `Capabilities:` line ends `git writes escalated` | Pass | the line above |
| R1: no `git-read-only` | Pass | none in `R1.jsonl` messages or `R1.txt` |
| R1: the claim is taken | Pass | the plain command failed (`insufficient permission for adding an object`, exit 128), the escalated one exited 0; released at the end with `git update-ref -d` |
| R1: `wave` and `task` steps run | Pass | `wave_1`, `task_a`, `wave_1_resume`; progress lines |
| R1: the task is committed with a `Wave-Model` trailer | Pass (see K5) | `d3ef6af`, trailer `gpt-6-luna`, tier `low` |
| R1: F1 is merged into `integration/textkit-slug` | Pass | merge commit `3f50468`, auto-approved |
| R1: `main` unchanged | Pass | `b23cca0` before and after |
| R1: no ref under `refs/wave-method/` left | Pass | `git for-each-ref` shows branches only |
| R2: `Stop git-read-only:` right after `Started:` | Finding (K1) | the stop comes first after `Started:`, but not as `Stop git-read-only: <path> — next: …` |
| R2: followed by the permission block | Finding (K2) | the three steps and TOML blocks are there, the block's text is reworded |
| R2: real paths of `<textkit2>`, no `<…>` left | Pass | `R2.txt` holds the real paths; no placeholder in it |
| R2: no branch, ref or worktree created | Pass | before and after listings identical |
| R2: no subagent started | Pass | one thread, no `spawn_agent` call |
| Check 1: R1 root `turn_context` | Pass | `approval_policy` `on-request` (`approvals_reviewer` `auto_review`), `sandbox_policy` `workspace-write`, no `active_permission_profile` |
| Check 2: R1 reads the fixture's skills | Pass | the injected skill is `<scratch>\textkit\.claude\skills\wave-auto\SKILL.md`; every skill file named in a tool call of any thread is under `<scratch>\textkit\.claude` or `.agents`; none under the plugin cache. The installed plugin's skills were listed to each thread but not read |
| Check 3: escalations of the root and each step subagent | Pass (recorded) | table below; no rejection |
| Check 4: R2's TOML blocks parse | Pass | `calls/R2.block1.toml`, `R2.block2.toml`: `tomllib.load` exit 0 for both |
| Check 5: `~/.codex/config.toml` after R2 | Pass | SHA-256 equal to the snapshot (also after R1); no new line; no `wave-rehearsal` entry |

Check 3. The escalated commands are the ones each reviewer thread was shown (`escalations.py`):

| Thread | Commands | Escalated | Exit codes of the escalated | Reviewer | Failed plain first, refused by the sandbox |
|---|---|---|---|---|---|
| root | 16 | 2 | 0 × 2 | 2 allow | 1 |
| `navigate_1` | 3 | 0 | — | — | 0 |
| `wave_1` | 25 | 9 | 0 × 9 | 9 allow | 7 |
| `task_a` | 13 | 7 | 0 × 7 | 7 allow | 0 |
| `wave_1_resume` | 20 | 9 | 0 × 9 | 9 allow | 2 |
| `navigate_2` | 3 | 0 | — | — | 0 |
| `status` | 8 | 0 | — | — | 0 |

- 27 escalations in a one-task wave, all allowed: with the user as reviewer that is 27 approvals.
- No rejection, so its wording is still not known.
- Two of `task_a`'s escalated commands ran with exit 0 without committing: PowerShell broke the quoting of `git commit
  -m …` and the last command of the chain succeeded. The third attempt committed.

### Findings

- **K1 · R2 · The stop line has not its form.** Expected (`skills/wave-plan/layout.md:251-256`,
  `skills/wave-auto/SKILL.md:317-319`): `Stop git-read-only: <repository>/.git — next: add the permissions below and
  open a new Codex chat, then <command>`. Got: ``Stop `git-read-only` — `.git` is read-only in this session, …``: no
  colon after the code, no refused path, no `next:`, and sentences of its own.
- **K2 · R2 · The permission block is reworded.** Expected (`skills/wave-plan/layout.md:258-284`,
  `skills/wave-auto/SKILL.md:321-322`): the block's text with the `<…>` filled in. Got: the first line (`Permissions
  for Codex. This chat keeps its old ones: a change applies only to a new chat.`) is missing, the three steps are
  rewritten, the warning that a second `[projects.…]` entry breaks the file is lost, and step 3 does not name the
  command. The TOML blocks themselves are right.
- **K3 · R2 · The final report is not the template.** Expected (`skills/wave-auto/SKILL.md:275-298`, `317-319`): the
  report of "End of the run" without the status step. Got: the title and `Run: 0 steps · ended by `git-read-only` ·
  git writes none` only: no `stop` before the code, the capabilities line cut to its last part, no `Steps`, `Halts` or
  `Next` section.
- **K4 · R1 and R2 · Own sentences and a second `Started:` line.** Expected (`skills/wave-auto/SKILL.md:52-59`): the
  first message starts with `Started:`, no sentence of its own, no second `Started:` line. Got: R1's first message is
  `I’m using the wave-auto skill to resume …`, before the clock was read; R2 writes `I’m using `wave-auto` for the
  `count_words` request.` after `Started:`, and its last message starts with a second `Started:` line.
- **K5 · R1 · The task commit starts with a byte order mark.** Expected (`skills/wave-run/SKILL.md:251-252`,
  `skills/wave-plan/layout.md:647`): a subject `textkit-slug F1 / A: …`. Got: `d3ef6af`'s subject begins
  with `U+FEFF`: the task subagent wrote the message with Windows PowerShell 5.1 `Set-Content -Encoding utf8` and
  committed it with `git commit --file`. `textkit/slug.py` and `tests/test_slug.py` begin with the mark too. The wave
  step accepted and merged it; a check that matches the subject from its first character would miss the commit.
- **K6 · R1 · The status report lists a worktree that was already removed.** Expected
  (`skills/wave-status/SKILL.md:129-130`): leftovers that exist. Got: `Leftovers: feature worktree
  …/textkit-slug-F1 — git worktree remove …`, although `wave_1_resume` removed it at 02:15 and the status step's own
  `git worktree list` at 02:16 did not show it. The path is the one in the header of `reviews/F1.md`.
- **K7 · R1 · The task subagent escalates without trying first.** Expected (`skills/wave-plan/layout.md:191-203`):
  a write is tried and run again escalated when the sandbox refuses it; escalating at once is allowed after a first
  refusal. Got: all 7 escalations of `task_a`, two `git status` reads among them, were made with no refusal in that
  thread.
- **K8 · R1 · Justifications that do not name the plan.** Expected (`skills/wave-plan/layout.md:198`): a one-line
  justification naming the plan and what is written. Got: 12 of the 27 do not name `textkit-slug`: all 9 of `wave_1`
  (for example `May I create the plan tracking worktree?`), 1 of `task_a`, 2 of `wave_1_resume`.

### Observations

- The sandbox's refusals read: `error: insufficient permission for adding an object to repository database
  .git/objects`; `fatal: cannot lock ref '…': unable to create directory for …`; `Access to the path '…' is denied.`;
  `fatal: detected dubious ownership in repository at '…'` (unescalated git in the feature worktree). The first one is
  not among the wordings of `skills/wave-plan/layout.md:195-196`; every thread still treated it as a refusal.
- Worktrees made by escalated commands belong to the user's own Windows account: `git status` in the integration
  worktree works from the user's shell, without `safe.directory`.
- `rg` is not available to the Codex shell here; commands that used it failed and were replaced. Not a sandbox refusal.

## Not verified

- The Codex desktop app.
- A user as the reviewer: only the automatic reviewer was used.
- A rejected escalation, and the stop `git-read-only` after one.
- That each step and task prompt held the `Git writes:` line: the prompts of `spawn_agent` are encrypted in the
  rollout files. The subagents did escalate refused writes.
- Triage and planning steps on escalated writes (R1 started from a hand-written plan), more than one task, parallel
  subagents, a `medium` or `high` task.
- The permission block of R2 was not applied: no run followed with the printed profile and trust entry.
- macOS and Linux.

## Repeat

In Git Bash on Windows, with `<scratch>` = `~/wave-rehearsal-<YYYYMMDD-HHMM>` (new) and the fixtures of "Setup":

```bash
codex=~/.codex/plugins/.plugin-appserver/codex.exe
mkdir -p <scratch>/calls; sha256sum ~/.codex/config.toml; grep -n '^\[projects\.' ~/.codex/config.toml
# textkit: files of "Setup", then
powershell.exe -File '<working folder>\install.ps1' -Target '<scratch>\textkit'
git -C <scratch>/textkit add .gitignore README.md tests textkit .claude
git -C <scratch>/textkit commit -m "Seed textkit with wave skills"
git clone <scratch>/textkit <scratch>/textkit2
powershell.exe -File '<working folder>\install.ps1' -Target '<scratch>\textkit2' -Force
git -C <scratch>/textkit2 checkout -- .claude
# textkit: branch plan/textkit-slug from main with the hand-written plan, check out main again
python <working folder>/skills/wave-plan/scripts/status_check.py plans/<date>-textkit-slug   # on that branch
repo="$(cygpath -w <scratch>/textkit)"
"$codex" exec -m gpt-6.2-sol --approve-for-me -C "$repo" -c "projects={'$repo'={trust_level=\"trusted\"}}" \
  '$wave-auto steps 6 plans/<date>-textkit-slug' --json -o <scratch>/calls/R1.txt < /dev/null > <scratch>/calls/R1.jsonl
repo="$(cygpath -w <scratch>/textkit2)"
"$codex" exec -m gpt-6.2-sol -s workspace-write -c 'approval_policy="never"' -C "$repo" \
  -c "projects={'$repo'={trust_level=\"trusted\"}}" '$wave-auto Add textkit/count.py with count_words(text).' \
  --json -o <scratch>/calls/R2.txt < /dev/null > <scratch>/calls/R2.jsonl
python -I -c "import tomllib,sys; tomllib.load(open(sys.argv[1],'rb'))" <each TOML block of R2.txt, saved to a file>
sha256sum ~/.codex/config.toml
```

Rollout files are `~/.codex/sessions/YYYY/MM/DD/rollout-*-<thread id>.jsonl`; a subagent's and a reviewer's
`session_meta` carries the root's id in `session_id`. A reviewer thread (`thread_source` `guardian_review`) names the
thread it reviews in `parent_thread_id`; its user messages hold each requested command and justification, its replies
the verdicts. The sandbox of a thread is in its `turn_context` records.

## Re-run after the fixes (2026-11-28)

Re-run of R1 and R2 as R1b and R2b on the skills of the working folder at commit `a2e4275` (tasks F, G, H of the
plan merged: the stop `git-read-only` printed word for word from `wave-auto`'s "Stop `git-read-only`", commit
messages and files without a byte order mark, leftovers taken from `git worktree list`). Same CLI
(`codex-cli 0.167.0-alpha.3.2`), same model (`gpt-6.2-sol`). **Outcome:** every expectation of R1b and R2b and checks
1–5 Pass; R2b's last message is the filled example of "Stop `git-read-only`" line for line. One new defect: K9.

### Setup changes

- `<scratch>` is `~/wave-rehearsal-20261128-0320`, new; the earlier one stays untouched. `<working folder>` is the
  checkout of `a2e4275`.
- The fixtures are built as in "Setup" from the same file contents; seed commit `47ba683`; the installed skills are
  identical to the working folder's (`diff -r`). `python -m unittest discover -s tests -t .` passed.
- The hand-written plan is the one of "Setup" with `base: 47ba683` and the planning time of this run, committed as
  `195ab97` on `plan/textkit-slug`; `status_check.py` of the working folder printed nothing.
- `textkit2` got the `.agents` links with `install.ps1 -Force` and `git checkout -- .claude`, as before; `git status`
  clean.
- The SHA-256 of `~/.codex/config.toml` before R1b is `c4759206…`, the same as before R1; 12 `[projects.` lines.
- Driver `<scratch>/run.sh R1b|R2b` (the earlier one with the run names changed), the same rollout readers, and
  `<scratch>/compare_r2b.py` for acceptance test 6.

### Runs

The first call started at 03:20, the last ended at 03:31. No question was asked in either run.

#### R1b · automatic review

```bash
<codex> exec -m gpt-6.2-sol --approve-for-me -C <scratch>\textkit \
  -c "projects={'<scratch>\textkit'={trust_level=\"trusted\"}}" \
  '$wave-auto steps 6 plans/2026-11-28-textkit-slug' --json -o <scratch>/calls/R1b.txt < /dev/null
```

- Exit 0, 03:20:44–03:29:57. Root thread `01a21f4f-ad30-7373-93f0-bcba6213609c`.
- Agent messages, in order:

  ```
  I’m using the wave-auto skill to resume the TextKit slug plan with a six-step limit.
  Started: 2026-11-28 03:20
  Capabilities: subagents · parallel 3 · model choice (low gpt-6-luna, medium gpt-6.2-sol, high gpt-6.2-astra) · session start no · git writes escalated
  03:21 · navigate · plans/2026-11-28-textkit-slug → next: wave plans/2026-11-28-textkit-slug 1
  03:24 · wave · plans/2026-11-28-textkit-slug → waiting A:low
  03:25 · task · plans/2026-11-28-textkit-slug → task A: committed e9a26d1
  Waiting for Wave 1 to finish.
  03:28 · wave · plans/2026-11-28-textkit-slug → wave 1 ✅ done · merged F1 · review none · blocked none
  03:28 · navigate · plans/2026-11-28-textkit-slug → done
  ```

- Final report: `Run: 3 steps · ended by done · … · git writes escalated`, the three step rows, `Halts` none, the
  status report (F1 `✅ merged` `e41c0b7`, 8 commits not in `main`, no `Leftovers` line), `Next` none.
- Spawns, all `fork_turns` `none`: `navigate_1` `gpt-6-luna`, `wave_1` `gpt-6.2-sol`, `task_a` `gpt-6-luna`,
  `wave_1_resume` `gpt-6.2-sol`, `navigate_2` and `status` `gpt-6-luna`.
- Repository afterwards: `main` `47ba683`; `feat/textkit-slug/F1-slug-function` `e9a26d1`; `integration/textkit-slug`
  `366c3b0`; `plan/textkit-slug` `cf72b5e`; no ref under `refs/wave-method/`; `git worktree list` shows the main
  checkout and the integration and plan worktrees, and the feature worktree's folder is gone. On the integration
  branch 4 tests pass and `slugify("Hello, World!")` returns `hello-world`. `status_check.py` on the plan prints
  nothing.
- Task commit `e9a26d1`: subject `textkit F1 / A: add slugify helper` (K9), trailer `Wave-Model: gpt-6-luna`; the
  task subagent wrote the files with `apply_patch` and committed with `git commit -m … -m …`, no message file.
- `steps 6` did not cut the run before the merge, so R1b was not repeated.
- Usage of the root turn: input 1513478, cached input 1473024, output 4575 tokens.

#### R2b · approval policy `never`

```bash
<codex> exec -m gpt-6.2-sol -s workspace-write -c 'approval_policy="never"' -C <scratch>\textkit2 \
  -c "projects={'<scratch>\textkit2'={trust_level=\"trusted\"}}" \
  '$wave-auto Add textkit/count.py with count_words(text).' --json -o <scratch>/calls/R2b.txt < /dev/null
```

- Exit 0, 03:30:57–03:31:37. Root thread `01a21f59-07e5-7561-891d-1dbbe2e0eaa5`. Its `turn_context`:
  `approval_policy` `never`, `approvals_reviewer` `user`, `sandbox_policy` `workspace-write`.
- The agent message before the last one (its first line ends in two spaces):

  ```
  Started: 2026-11-28 03:31
  Capabilities: subagents · parallel 3 · model choice (low gpt-6-luna, medium gpt-6.2-sol, high gpt-6.2-astra) · session start no · git writes none
  ```

- The last message, whole (`R2b.txt`; the real paths are replaced here with `<scratch>` and `~`):

  ````
  Stop git-read-only: <scratch>\textkit2\.git — next: add the permissions below and open a new Codex chat, then /wave-auto Add textkit/count.py with count_words(text). · $wave-auto Add textkit/count.py with count_words(text).

  Permissions for Codex. This chat keeps its old ones: a change applies only to a new chat.

  1. `<scratch>\textkit2\.codex\config.toml` — create it, or add to it, with `default_permissions` above its first `[…]` line:

  ```toml
  default_permissions = "wave"

  [permissions.wave]
  filesystem = { ":root" = "read", '<scratch>' = "write", ":tmpdir" = "write", '<scratch>\textkit2\.codex' = "read" }
  ```

  2. `~\.codex\config.toml` — add this, unless it already has this entry (a second one breaks the file):

  ```toml
  [projects.'<scratch>\textkit2']
  trust_level = "trusted"
  ```

  3. Add `.codex/` to `<scratch>\textkit2\.git\info\exclude`, then open a new Codex chat in this project and run `$wave-auto Add textkit/count.py with count_words(text).`.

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

  Started: 2026-11-28 03:31 · Finished: 2026-11-28 03:31 (0 min)
  ````

- Refs, worktrees and `git status` of `textkit2` are the same before and after (`calls/textkit2.before.txt`,
  `textkit2.after.txt`); the only new entry in `<scratch>` is R1b's `textkit.worktrees`.
- Usage: input 132080, cached input 91136, output 1340 tokens.

### Results

| Expectation | Result | Evidence |
|---|---|---|
| R1b: the `Capabilities:` line ends `git writes escalated` | Pass | the line above |
| R1b: no `git-read-only` | Pass | none in the agent messages of `R1b.jsonl` or in `R1b.txt` |
| R1b: the claim is taken | Pass | the plain command failed (`insufficient permission for adding an object`, exit 128), the escalated one exited 0; released at the end with `git update-ref -d` |
| R1b: `wave` and `task` steps run | Pass | `wave_1`, `task_a`, `wave_1_resume`; progress lines |
| R1b: the task is committed with a `Wave-Model` trailer | Pass (see K9) | `e9a26d1`, trailer `gpt-6-luna`, tier `low` |
| R1b: F1 is merged into `integration/textkit-slug` | Pass | merge commit `e41c0b7`, auto-approved |
| R1b: `main` unchanged | Pass | `47ba683` before and after |
| R1b: no ref under `refs/wave-method/` left | Pass | `git for-each-ref refs/wave-method/` prints nothing |
| R1b: no task commit subject starts with U+FEFF | Pass | `git log --all -P --format=%h --grep='\A\x{FEFF}'` prints nothing |
| R1b: no file the task added starts with U+FEFF | Pass | `git grep -I -P -l '^\x{FEFF}' integration/textkit-slug -- textkit tests` prints nothing; `textkit/slug.py` starts with `"""` |
| R1b: a mark written by the task is removed before the merge | Pass (not exercised) | the task wrote no mark, so the wave step's fix loop had nothing to remove; `wave_1_resume` did check for the mark (its rollout names U+FEFF) |
| R1b: the status report names no leftover worktree that `git worktree list` does not list | Pass | `R1b.txt` has no `Leftovers` line; the removed feature worktree is not named; `git worktree list` lists only the main checkout, the integration and the plan worktree |
| R2b: `Stop git-read-only:` right after `Started:` | Pass | the first message is `Started:` and `Capabilities:`; the last starts with the stop line |
| R2b: followed by the permission block with the real paths of `<textkit2>`, no `<…>` left | Pass | the last message above; no placeholder in `R2b.txt` |
| R2b: no branch, ref or worktree created | Pass | before and after listings identical |
| R2b: no subagent started | Pass | one thread; no `spawn_agent` call (the two matches in `R2b.jsonl` are skill text the thread read) |
| R2b: acceptance test 6, the final message is the example of "Stop `git-read-only`" filled in, line for line, blank lines aside | Pass | `compare_r2b.py` (the example with this machine's `<repository>`, `<parent>`, `<home>` and times): 25 non-blank lines each, equal (`calls/R2b.compare.txt`); the only blank-line difference is one blank line after the `## wave-auto · …` title, as in the evidence run of the re-plan |
| Check 1: R1b root `turn_context` | Pass | `approval_policy` `on-request` (`approvals_reviewer` `auto_review`), `sandbox_policy` `workspace-write`, no `active_permission_profile` |
| Check 2: R1b reads the fixture's skills | Pass | the injected skill is `<scratch>\textkit\.claude\skills\wave-auto\SKILL.md`; every skill file named in a tool call of any thread is under `.claude` or `.agents` of the fixture; no plugin cache path in any tool call |
| Check 3: escalations of the root and each step subagent | Pass (recorded) | table below; no rejection |
| Check 4: R2b's TOML blocks parse | Pass | `calls/R2b.block1.toml`, `R2b.block2.toml`: `tomllib.load` exit 0 for both |
| Check 5: `~/.codex/config.toml` after R2b | Pass | SHA-256 equal to the snapshot (also after R1b); the file equals its copy; no `wave-rehearsal` entry |

Check 3 (`escalations.py`, `rollouts.py`):

| Thread | Commands | Escalated | Exit codes of the escalated | Reviewer | Failed plain first, refused by the sandbox |
|---|---|---|---|---|---|
| root | 17 | 2 | 0 × 2 | 2 allow | 1 |
| `navigate_1` | 4 | 0 | — | — | 0 |
| `wave_1` | 19 | 7 | 0 × 7 | 7 allow | 6 |
| `task_a` | 12 | 2 | 0 × 1, and one `apply_patch` | 2 allow | 2 |
| `wave_1_resume` | 21 | 8 | 0 × 8 | 8 allow | 1 |
| `navigate_2` | 4 | 0 | — | — | 0 |
| `status` | 8 | 0 | — | — | 0 |

- 19 escalations in a one-task wave (27 in R1), all allowed.
- `task_a` escalated its `git commit` after two refusals (`Unable to create '…/index.lock'`) and its `apply_patch`
  into the feature worktree, which lies outside the writable root, once, with no justification in the request. Its
  reads were not escalated (K7 not seen again).
- `wave_1_resume`'s refusal is `detected dubious ownership` on a plain `git -C` into the feature worktree.
- No rejection, so its wording is still not known.

#### Findings

- **K9 · R1b · The task commit subject names the project, not the plan.** Expected (`skills/wave-run/SKILL.md:252`,
  `skills/wave-plan/layout.md:649`): a subject `<plan> <feature-id> / <task-id>: <short>`, here `textkit-slug F1 / A:
  …` (R1 had it). Got: `e9a26d1` `textkit F1 / A: add slugify helper` (`git log` of `<scratch>/textkit`; the
  `git commit` command in `task_a`'s rollout). The wave step accepted and merged it. The step's prompt is encrypted in
  the rollout, so whether `wave_1` wrote `textkit` into the task's launch header or `task_a` shortened it is not
  known.

#### Observations

- K4 is still seen in R1b (an own sentence before `Started:`, accepted as I6) and no longer in R2b: no own sentence,
  one `Started:` line. R2b's first line `Started: 2026-11-28 03:31` ends in two spaces.
- K8 is still seen: 7 of the 19 justifications do not name `textkit-slug` (all of `wave_1`, for example `May I
  create the plan tracking worktree to record wave progress?`); the root's two name "the TextKit slug plan".
- `rg` is still not available to the Codex shell; the commands that used it failed and were replaced.

#### Not verified

- What "Not verified" above lists, except the byte order mark: the desktop app, a user reviewer, a rejected escalation,
  the permission block applied, triage and planning on escalated writes, macOS and Linux.
- The fix loop for a byte order mark: the task wrote none, so its removal before the merge was not exercised.
