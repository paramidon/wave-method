# Rehearsal: the split shared reference in Codex

2026-11-28 · `codex-cli 0.167.0-alpha.3.2` (Windows, the copy that ships with the Codex desktop app) · model
`gpt-6.2-sol` · source commit `0ac6af0` (the working folder before this record).

Rehearsal of feature F1 "A Codex session can read the whole shared reference": one `$wave-auto` run on the split
reference, to see whether every session receives the skill files its role requires. **Outcome: not every session
does.** All 9 threads that opened `layout.md` received all of it, and no skill file was read by a search, a line range
or its headings. But 3 of the 8 threads that require `layout*.md` files missed one of them (E1 not met), one of those
three also missed much of `wave-run/SKILL.md` (E2 not met), and the run ended at its limit of 6 steps before F1 was
merged (E3 not met). Findings S1–S8.

## Setup

- `<codex>` is `~/.codex/plugins/.plugin-appserver/codex.exe`, signed in. `~/.codex/config.toml` was not edited: its
  SHA-256 (`c4759206…`) is the same before and after, with 12 `[projects.` lines and no `wave-rehearsal` entry. Trust
  was given for the call with `-c "projects=…"`.
- `<scratch>` is `~/wave-rehearsal-20261128-1710`, a new folder outside every repository and the temp folder.
- Fixture `<scratch>/textkit`, built as in "Setup" of `codex-escalated-writes.md` from the same file contents, with the
  skills of the working folder installed by `install.ps1` (identical by `diff -r`, `__pycache__` aside). Seed commit
  `2c897c6`; `python -m unittest discover -s tests -t .` passed (1 test, Python 3.14.6).
- The same hand-written plan `plans/2026-11-28-textkit-slug/` (slug `textkit-slug`, `Flow: autonomous`, F1, wave 1,
  task A, `low`) with `base: 2c897c6`, committed as `fb20f2a` on `plan/textkit-slug`. `status_check.py` printed
  nothing.
- Call: stdin closed, no `--ephemeral`, no bypass flag, no `danger-full-access`, no permission profile; the `CLAUDE*`
  and `ANTHROPIC*` variables unset. Driver `<scratch>/run.sh`, output under `<scratch>/calls/`; coverage script
  `<scratch>/coverage.py` (result `calls/R1.coverage.txt`, per read `calls/R1.reads.txt`).

## Run

```bash
<codex> exec -m gpt-6.2-sol --approve-for-me -C <scratch>\textkit \
  -c "projects={'<scratch>\textkit'={trust_level=\"trusted\"}}" \
  '$wave-auto steps 6 plans/2026-11-28-textkit-slug' --json -o <scratch>/calls/R1.txt < /dev/null
```

- One call, exit 0, 17:10:24–17:24:04. Root thread `01a22247-409e-74c2-96e2-78d0625487e7`. No question was asked.
- Every thread's `turn_context`: `approval_policy` `on-request`, `approvals_reviewer` `auto_review`, `sandbox_policy`
  `workspace-write`, no `active_permission_profile`. The injected skill is the fixture's `wave-auto/SKILL.md`; no tool
  call named a path of the plugin cache.
- Agent messages before the final report:

  ```
  I’ll use `wave-auto` to resume `plans/2026-11-28-textkit-slug` with a six-step limit.
  Started: 2026-11-28 17:10
  Capabilities: subagents · parallel 3 · model choice (low gpt-6-luna, medium gpt-6.2-sol, high gpt-6.2-astra) · session start no · git writes escalated
  17:11 · navigate · plans/2026-11-28-textkit-slug → next: wave plans/2026-11-28-textkit-slug 1
  17:13 · wave · plans/2026-11-28-textkit-slug → waiting A:low
  17:14 · task · plans/2026-11-28-textkit-slug → task A: committed d1e0adf
  17:16 · wave · plans/2026-11-28-textkit-slug → waiting A:low
  17:18 · task · plans/2026-11-28-textkit-slug → task A: committed e9eebf3
  17:20 · wave · plans/2026-11-28-textkit-slug → waiting A:low. All four suite tests passed. The wave review found a Unicode edge case involving `İ` and requested a second fix.
  17:22 · task · plans/2026-11-28-textkit-slug → task A: committed 592accb
  ```

- Final report: `Run: 6 steps · ended by rail: steps 6 · … · git writes escalated`, six step rows, `Halts` none, the
  status report (F1 `🔄 in progress`), `Next`: `Continue: …`.
- Spawns, all `fork_turns` `none`: `navigate_1` `gpt-6-luna`, `wave_1` `gpt-6.2-sol`, `task_a` `gpt-6-luna`,
  `wave_1_resume` `gpt-6.2-sol`, `task_a_fix` `gpt-6-luna`, `wave_1_resume_2` `gpt-6.2-sol`, `task_a_fix_2` and
  `status` `gpt-6-luna`. No thread was compacted.
- Repository afterwards: `main` and `integration/textkit-slug` `2c897c6`; `feat/textkit-slug/F1-slug-function`
  `592accb` (5 tests pass); `plan/textkit-slug` `66aca2c`; the claim `refs/wave-method/claims/integration/textkit-slug`
  stays (waiting for task mode), the coordinator claim is released.
- Usage of the root turn: input 1961914, cached input 1916160, output 5475 tokens.

## What each thread received

A line of a skill file (white space and non-ASCII characters removed, at least 25 characters long) counts as received
when it appears in a tool output of the thread or in a message injected into it. Line numbers are those of the files at
the source commit. Reviewer threads are left out.

Sets of required files:

- root: `wave-auto/SKILL.md`; `layout.md`, `-agents`, `-codex`, `-flow`, `-integration`, `-coordinated` (a name that
  starts with `-` is `layout-<name>.md`);
- wave: `wave-run/SKILL.md`, `task-mode.md`, `autonomous.md`, for a resume also `merge.md`; `layout.md`, `-plans`,
  `-agents`, `-codex`, `-flow`, `-integration`, `-coordinated`;
- task: `wave-run/SKILL.md`, `task-mode.md`; `layout.md`, `-agents`, `-codex`, `-coordinated`;
- status: `wave-status/SKILL.md`; `layout.md`, `-plans`, `-flow`, `-integration`;
- navigate: `wave-auto/navigator.md`.

No shell command of any thread read two skill files. "One script" below is one `exec` call that ran several commands and
printed their outputs together.

| Thread | Required | Missing line ranges | Reads that were cut, sliced or combined |
|---|---|---|---|
| root | root | none | five `layout-*.md` printed by one script: output cut (1767 tokens, in `-flow` and `-integration`); both read again |
| `navigate_1` | navigate | none | none cut; it also read `layout.md` and `-coordinated`, which its role does not list (S6) |
| `wave_1` | wave | none | six `layout-*.md` printed by one script: cut (5302 tokens); `-flow`, `-integration`, `-agents` printed again |
| `task_a` | task | none | none: one file per call |
| `wave_1_resume` | wave, resume | `layout-plans.md` 1, 9-163 (all of it but one line); `layout-agents.md` 84-87 | six `layout-*.md` printed by one script: cut (5494 tokens); only `-integration` read again (S2) |
| `task_a_fix` | task | none | none: one file per call |
| `wave_1_resume_2` | wave, resume | none | six `layout-*.md` printed by one script: cut (5494 tokens); `-agents`, `-flow`, `-integration` read again |
| `task_a_fix_2` | task | `wave-run/SKILL.md` 129-247, 249-266, 270, 279-296, 298-307; `layout-codex.md` 1, 5-107 (all of it but one line) | `wave-run/SKILL.md` read in one command with a directory listing, limit 6000 tokens: cut (3952 tokens), not read again (S3); `layout-codex.md` never read (S4) |
| `status` | status | `layout-integration.md` 1, 7-122, 126-189 (all of it but two lines) | `layout-integration.md` never read (S5) |

The "one line" counted as received in a file that was not read is the sentence "Part of the shared reference …", which
every `layout-*.md` holds.

## Results

| Expectation | Result | Evidence |
|---|---|---|
| E1: every thread received every line of its required `layout*.md` files | **Not met** | 5 of 8 threads did; `wave_1_resume`, `task_a_fix_2` and `status` did not (S2, S4, S5) |
| E2: every thread received every line of its other required files | **Not met** | all but `task_a_fix_2`, which missed lines 129-307 of `wave-run/SKILL.md` for the most part (S3) |
| E3: F1 merged into the integration branch, `main` unchanged, `status_check.py` silent | **Not met** | `main` unchanged and `status_check.py` silent, but F1 is not merged: `ended by rail: steps 6` (S1) |

## Recorded without a verdict

- Escalation requests: 27, all allowed. 15 justifications name `textkit-slug` (root 2 of 2, wave steps 11 of 14, task
  steps 2 of 11); one request, an `apply_patch`, has no justification.
- Review brief: none was written (F1 did not reach review), so its `## Check` section could not be looked at.

## Findings

- **S1 · The run ended before the merge.** Expected: F1 merged into `integration/textkit-slug`, as in R1 and R1b of
  `codex-escalated-writes.md`. Got: the wave step sent task A back twice (the report lines of its commit, S7; then
  `slugify(chr(0x130))` returning `i` and a combining dot), so the six steps of `steps 6`
  (`skills/wave-auto/SKILL.md:264-266`) were used up with F1 `🔄 in progress`. The call was not repeated.
- **S2 · Files read one per command are still printed together and cut.** Expected (`skills/wave-plan/layout.md:21-24`):
  each file whole; the missing lines of a cut output read before going on. Got: the root and all three wave threads
  (all `gpt-6.2-sol`) read each file by its own command but printed five or six of them in one script, whose output was
  cut in the middle. Three of the four read the cut files again; `wave_1_resume` read only `layout-integration.md`
  again, never received `layout-plans.md` ("Statuses", "Running waves", "Problem log", "Markdown rules") or lines
  84-87 of `layout-agents.md`, and went on to write the plan and the claim.
- **S3 · A low limit still cuts a long `SKILL.md`.** Expected (`skills/wave-run/SKILL.md:20-22`): whole files, read
  alone. Got: `task_a_fix_2` ran `Get-Content -Raw …/wave-run/SKILL.md; Get-ChildItem …` with `max_output_tokens` 6000
  and did not read the cut lines. It received all of `task-mode.md`. The solution of the plan names this limit.
- **S4 · A task session did not read `layout-codex.md`.** Expected (`skills/wave-plan/layout.md:50`): a task-mode
  session in Codex reads it. Got: `task_a_fix_2` read `layout.md`, `-coordinated` and `-agents` only, then made
  escalated git writes.
- **S5 · The status step did not read `layout-integration.md`.** Expected (`skills/wave-plan/layout.md:53`): read when a
  plan is in autonomous flow. Got: it read `layout.md`, `-plans`, `-flow` and `-coordinated` before any plan file, saw
  the autonomous plan afterwards and did not go back for `-integration`.
- **S6 · The navigator read layout files.** Expected (`skills/wave-plan/layout.md:40` and `44-45`): `navigator.md` and
  the git state it names, no `layout-*.md`. Got: `navigate_1` read `layout.md` and `layout-coordinated.md`.
- **S7 · The task commit's report lines had not their form.** Expected (`skills/wave-run/task-mode.md:40-41`): the four
  lines as one paragraph right before the trailer block. Got: `d1e0adf` holds all four on one line with no blank line
  before `Wave-Model`; the wave step asked for a fix. The first commit of the second fix (`ffaa67e`) held literal `\n`
  between them, and the task rewrote it itself.
- **S8 · The coordinator writes sentences of its own.** Expected (`skills/wave-auto/SKILL.md:49-56`): only the lines
  the skill names, one line per step. Got: a sentence before `Started:` (seen before, K4 of
  `codex-escalated-writes.md`), and two sentences added to the 17:20 progress line.

## Not verified

- The merge path: no thread merged F1. Both resume threads received `merge.md`, but neither used it to merge, no review
  brief was written and no second `navigate` step ran.
- Whether a thread read a line before or after the step that needed it: the evidence rule counts a line received at any
  time in the thread.
- Planning and triage in Codex, the Codex desktop app, a user as the reviewer, `high` or `medium` tasks, parallel
  subagents, macOS and Linux.
- One run: which reads a model prints together or cuts differs between threads of the same run.
