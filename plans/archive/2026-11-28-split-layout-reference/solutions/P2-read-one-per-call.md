# P2. Sessions still miss reference files, and the merge path was not rehearsed
Re-plan of the open entries I3, I5, I6 and I8 of wave 1 (task D, the first Codex rehearsal) · feature F1

## Cause

Evidence: `docs/rehearsals/codex-split-layout.md` on `feat/split-layout-reference/F1-split-shared-reference` at
`152f07b`, findings S1–S5.

- I3 (S2): the reading rule of `skills/wave-plan/layout.md:21-24` and the five `SKILL.md` texts say "with a command
  that reads that file alone". The root and all three wave threads (`gpt-6.2-sol`) obeyed it per shell command, but
  ran five or six such commands in one script, so one tool output held five or six files and was cut in the middle.
  `wave_1_resume` read only one of the cut files again and never received `layout-plans.md`. The same pattern cut
  `wave-run/SKILL.md` for `task_a_fix_2` (S3): `Get-Content -Raw …/SKILL.md; Get-ChildItem …` in one call.
- I5 (S4): a task-mode session reads `wave-run/SKILL.md`, then `wave-run/task-mode.md`, which says "Read only
  `README.md`, the wave file and the solution files the prompt names" (`task-mode.md:27-28`) and names no reference
  file. `task_a_fix_2` never opened `layout-codex.md`, then made escalated git writes.
- I6 (S5): `layout.md`, "Who reads what", lets `wave-status` read `layout-integration.md` only for "a plan or a triage
  in autonomous flow". The status thread read the reference files before any plan file, so it did not know yet; it
  saw the autonomous plan afterwards and did not go back.
- I8 (S1): the run used `steps 6`; the wave step sent the fixture's task back twice, and the run ended with F1
  `🔄 in progress`, before any merge or review brief.

## Approach

- I3: the unit of a read is the **tool call**, not the shell command. Every reading text says "in a tool call of its
  own that prints that file and nothing else", and the rule in `layout.md` says outright that a script running several
  commands is one tool call. This also covers the S3 pattern (a file and a directory listing in one call).
- I5: `task-mode.md`, which a task-mode session reads first and whole, names the reference files that session reads,
  and its "Read only" sentence is limited to the plan files.
- I6: `wave-status` reads `layout-integration.md` always (14318 bytes): it cannot know the flow of the plans before it
  reads them, and a second pass is easier to skip than a fixed list.
- I8: one more Codex run, the same as the first except `steps 10` and the skills after the fixes above. It also checks
  that the fixes work (E4).

Not chosen:

- Telling `wave-status` to come back for `layout-integration.md` after it read the plan headers (I6, the second
  proposal): the first run shows a thread does not come back for a file it skipped (S2, S5).
- Changing the "Who reads what" row of the task-mode session (I5): the row is right; the session never read it with
  that in mind, because its own file told it to read only plan files.
- A smaller fixture task, so that fewer fix rounds are needed (I8): the run would no longer compare with the first.

## Texts

Re-wrap lines outside tables to the width of each file (about 120 columns). Keep a blank line before and after every
table, list and fenced block.

### `skills/wave-plan/layout.md`

The paragraph that starts "**Read every skill file whole**" (section "Files of this reference") becomes:

> **Read every skill file whole**, each in a tool call of its own that prints that file and nothing else: never by a
> search, a line range or the headings only, never two skill files in one tool call, and never a skill file together
> with the output of another command. A script that runs several commands is one tool call. Codex cuts a long output
> in the middle, and a rule you did not receive still binds you; when an output says it was cut, read the missing lines
> before you go on. Read the files your row of "Who reads what" lists before you act, and any other file before the
> first step that needs a section of it.

In the second table of "Who reads what", the `wave-status` row becomes:

```
| `wave-status` | `layout-plans.md`, `layout-flow.md`, `layout-integration.md` | — |
```

### The five `SKILL.md` files

Replace the words "with a command that reads that file alone" by "in a tool call of its own that prints that file and
nothing else" in each of these places, and change nothing else in them:

| File | Line at `152f07b` | Paragraph |
|---|---|---|
| `skills/wave-run/SKILL.md` | 14–15 | "**A task-mode session** …" ("whole and with a command …" → "whole and in a tool call …") |
| `skills/wave-run/SKILL.md` | 20–21 | "## Layout" |
| `skills/wave-plan/SKILL.md` | 15–16 | "## Layout" |
| `skills/wave-auto/SKILL.md` | 16–17 | "## Layout" |
| `skills/wave-status/SKILL.md` | 39–40 | "## What to read", first paragraph |
| `skills/wave-triage/SKILL.md` | 8–9 | the paragraph that starts "Folder layout and branch names" |

### `skills/wave-run/task-mode.md`

After the first paragraph ("Read by the `wave-run` coordinator … after `SKILL.md`."), a new paragraph:

> A task-mode session reads these skill files right after its tier gate (below): `wave-plan/layout.md` and
> `wave-plan/layout-agents.md`; in Codex also `wave-plan/layout-codex.md`, whose git-write rules hold for every write
> of the session; in a coordinated run also `wave-plan/layout-coordinated.md`. Each whole, in a tool call of its own
> that prints that file and nothing else.

In the "Task session" item, the text from "Then check the wave is 🔄" to "the solution files the prompt names."
becomes:

> Then read the skill files named at the top of this file. Then check the wave is 🔄 with `Waiting: task mode` naming
> `<ID>`, and that the session has the task's `Needs`; otherwise stop `capability-missing`. Of the plan, read only
> `README.md`, the wave file and the solution files the prompt names.

### `skills/wave-plan/CHANGELOG.md`

In the `- Unreleased` item, "and every skill reads them whole, one per command:" becomes "and every skill reads them
whole, each in a tool call of its own that prints nothing else; a task-mode session is told which of them to read, and
`wave-status` always reads the integration file:".

## Rehearsal, run 2

Run it as solution `P1-split-layout.md`, "Rehearsal", describes, with these differences:

- The skills of the working folder after the text changes above (the head of the feature branch).
- A new scratch folder `~/wave-rehearsal-<YYYYMMDD-HHMM>`; the first run's folder stays as it is.
- The same fixture and the same hand-written plan as run 1 ("Setup" of `docs/rehearsals/codex-split-layout.md`, built
  as in "Setup" of `docs/rehearsals/codex-escalated-writes.md`), the same Codex binary, model `gpt-6.2-sol`, the same
  trust option and the same call (section "Run" of the first record), except the argument
  `'$wave-auto steps 10 plans/2026-11-28-textkit-slug'`.
- Required files per thread: the table of P1, "Rehearsal", unchanged.

Evidence: the rule of P1, "Rehearsal" (a line is received when it appears in a tool output of the thread or in a
message injected into it). Also, for each tool call of a thread that is not a reviewer, the skill files whose path its
command names and whether the command runs anything else (a listing, a git command, a second file).

Expectations:

- E1, E2, E3: as in P1, "Rehearsal".
- E4: no tool call of a thread reads two skill files, or a skill file together with another command.

Also record, without a verdict: the number of steps used and how the run ended (`ended by rail`, `done`, a halt);
how many escalation justifications name the plan slug; whether the review brief has its `## Check` section.

Record in `docs/rehearsals/codex-split-layout.md`, below the sections of run 1, which stay word for word: a section
`## Run 2: one file per tool call, steps 10` with sub-sections `### Setup` (only what differs from run 1), `### Run`,
`### What each thread received` (the table of run 1, one row per thread), `### Results` (columns Expectation, Run 1,
Run 2, Evidence; E4 has `—` under run 1), `### Recorded without a verdict`, `### Findings` (`T1`, `T2`, …; a step that
differs from its expectation is a finding; nothing is fixed) and `### Not verified`. Add one sentence with the outcome of
run 2 to the end of the introduction paragraph. The call is not repeated when it ends early again.

## Limits

- `wave-run/SKILL.md` (38.5 KB) and the other long `SKILL.md` files stay as they are: a read in a call of its own with
  a low output limit still cuts them; the user accepted this limit (I4).
- One more run is still one run per change (I11, accepted): a pass of run 2 does not prove every run.
- The navigator may still read reference files it does not need (I7, accepted); run 2 records it without a verdict.

## Acceptance tests

1. `git grep -n "with a command that reads that file alone" -- skills` prints nothing.
2. `git grep -n "in a tool call of its own" -- skills` finds `wave-plan/layout.md`, `wave-run/task-mode.md` (1),
   `wave-run/SKILL.md` (2), and `wave-plan`, `wave-auto`, `wave-status` and `wave-triage` `SKILL.md` (a line break may
   split the words: then check by reading).
3. In `skills/wave-plan/layout.md`, the `wave-status` row of the second table of "Who reads what" is exactly the row
   given in "Texts" (check by reading).
4. `python skills/wave-plan/scripts/test_layout.py` → OK (also every `layout*.md` at most 16000 bytes);
   `python skills/wave-plan/scripts/test_status_check.py` → OK; `git diff --check main` → no output.
5. `docs/rehearsals/codex-split-layout.md` has the section `## Run 2: one file per tool call, steps 10` with E1–E4 and
   their results.
