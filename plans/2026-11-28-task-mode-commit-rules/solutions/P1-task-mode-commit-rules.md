# P1. A task-mode session can miss the task commit rules
User problem: a Codex task session never received the commit rules, because its read of `wave-run/SKILL.md` was cut at
the output limit · feature F1

## Cause

`wave-run/task-mode.md`, "Task session", does not state the commit rules. It says to commit "as the header of `SKILL.md`
step 4 says": a code block in the middle of a 36 KB file, written for the coordinator that launches a subagent. A
task-mode session gets no such header and has to find it by reading. Codex keeps the head and the tail of an output over
its limit and drops the middle.

Evidence, read on 2026-11-28 from the rollouts in `~/.codex/sessions/2026/11/28/` of the two runs of
`docs/rehearsals/codex-escalated-writes.md`, by comparing every line of the skill files of each run's fixture with every
tool output of the thread:

| Thread | Read of `wave-run/SKILL.md` (about 9450 tokens) | Never received | Task commit subject |
|---|---|---|---|
| R1b `task_a` (`rollout-2026-11-28T03-24-09-…`) | alone, `max_output_tokens: 5000`, "4454 tokens truncated" | lines 116–306 of 428 (the report block at 263–270 reached it only through `task-mode.md`): steps 1–4, the whole launch header, the start of step 5 | wrong (K9) |
| R1 `task_a` (`rollout-2026-11-28T02-11-14-…`) | alone, `max_output_tokens: 12000`, not cut | nothing | right |

So the rules R1b never read: add files by name, never `git add -A`, `git add .` or `git commit -a`; no generated files;
UTF-8 without a byte order mark and the commands that write it; do not switch branches, merge, push or touch other
worktrees; the trailer block form beyond what `task-mode.md` says; commit messages in English.

Also seen:

- Both task sessions received all of `task-mode.md` (61 lines, 4.7 KB). R1b read it in one command with
  `wave-plan/layout.md`, the plan README and the wave file (19207 tokens, limit 10000): it survived only because it
  fell into the kept tail.
- R1b `task_a` never received lines 212–692 of `wave-plan/layout.md` (R1: 212–804). That file does not fit one read.
- The size at which an output is cut is chosen by the model, call by call (5000, 10000 and 12000 seen).

## Approach

- `task-mode.md` states the commit rules itself, in a section "Commit rules". It is short enough to be read whole, and
  the task sessions of both runs did receive it.
- `SKILL.md` sends a task-mode session to `task-mode.md` near its top, before the long part: the head of a cut read is
  kept. The session is told to read it with a command of its own, so no other file pushes it into the dropped middle.
- The launch header keeps its own copy: a subagent gets it verbatim in its prompt, so no read can cut it. One sentence
  in step 4 says the two change together.

Not chosen:

- Putting the rules into the `wave-auto` step prompt. It reaches a subagent whole, but it would be a third copy, and a
  task session the user starts by hand (`$wave-run <plan folder> <N> task <ID>`) never gets that prompt.
- Telling every reader to read long files in parts. It is a wider change, it relies on the model noticing a cut, and the
  rules of a task commit do not need it once they are in the short file.
- Moving the launch header into a file of its own that both paths read. The coordinator would then depend on one more
  read before it launches a task.

What `plans/2026-11-28-task-subject-slug/` changes (the meaning of `<plan>`, the sub-item "Commit subject" of
`task-mode.md`, the check of step 5, the header's message line) is not repeated here. This plan builds on it.

## Edits

The texts below assume that plan's feature is in the branch.

### `skills/wave-run/task-mode.md`

1. Replace the line

   ```
   Read by the `wave-run` coordinator only when `SKILL.md` step 1 says so.
   ```

   with

   ```
   Read by the `wave-run` coordinator when `SKILL.md` step 1 says so, and by a task-mode session as its first file after
   `SKILL.md`.
   ```

2. Under "Task session", replace the whole sub-item that starts "Otherwise do the task from its" (it has the words "as
   the header of `SKILL.md` step 4 says") with

   ```
     - Otherwise do the task from its prompt in the prepared worktree, commit there by "Commit rules" below, run the
       check command, write nothing under `plans/`, and report the result in the language of the user's messages in this
       session and the next command `/wave-run <plan folder> <N>` · `$wave-run <plan folder> <N>`.
   ```

   The sub-item "Commit subject" after it stays as it is.

3. A new section right before "## Fix requests", after the report block:

   ```
   ## Commit rules

   They hold for every commit of a task session, a fix commit and a reworded one included. They are written out here
   because a task session cannot rely on seeing the launch header of `SKILL.md` step 4.

   - Commit on the branch of the prepared worktree. Do not switch branches, do not merge, do not push, do not touch other
     worktrees or the main checkout.
   - Add every file you created or changed for the task by name (`git add <file> …`; never `git add -A`, `git add .` or
     `git commit -a`), and never commit generated files (bytecode, caches, build or test output).
   - Subject: `<plan> <feature-id> / <task-id>: <short>`; what `<plan>` is: "Commit subject" under "Task session".
   - End the message with one trailer block: a blank line, then `Wave-Model: <the exact model ID this session runs on>`
     and any other trailer (`Co-Authored-By: …`) on the lines right after it, with no blank line between them.
   - Write the message and every file as UTF-8 without a byte order mark: commit with
     `git commit -m "<subject>" --trailer "Wave-Model: <model ID>"` (one more `--trailer` per other trailer,
     `-m "<body>"` before them when you need one), or with `git commit --file <file>` where the file was written without
     a mark (bash `printf`; PowerShell `[System.IO.File]::WriteAllText(<path>, <text>)`). Never write a message or a
     file with Windows PowerShell's `Set-Content`, `Out-File` or `>`, which add the mark.
   - Write code, comments, docs and commit messages in English, even where the existing text is not.
   - In Codex, when the sandbox refuses a write (`.git`, a ref, a file or a check in a worktree), run the same command
     again with escalated permissions; asking for them is not a question to the user. If that is refused too, or this
     session cannot ask for them, stop with
     `Stop git-read-only: <the refused path> — next: <the command to run again>`. Never work around a refusal.
   ```

4. In "Fix requests", replace the words "commits it with a new report block, and runs the check." with

   ```
   commits it by "Commit rules" with a new report block, and runs the check. A request that says "as the header says"
   means "Commit rules".
   ```

### `skills/wave-run/SKILL.md`

1. A new paragraph between the paragraph that starts "Skill paths such as" and the heading "## Layout":

   ```
   **A task-mode session** (arguments `… task <ID>`): read `wave-run/task-mode.md` next, before any other file, whole and
   with a command that reads that file alone (read together with long files, its middle can be cut). Its "Commit rules"
   cover every commit of such a session, which gets no launch header (step 4).
   ```

2. In the table of step 4, add to the end of the second cell of the row "Task mode":

   ```
   It gets no launch header: `task-mode.md`, "Commit rules", repeats the header's commit rules, so change both together.
   ```

### `skills/wave-plan/CHANGELOG.md`

Append to the `- Unreleased` item, as its last sentences:

> A task-mode session reads its commit rules in `wave-run/task-mode.md`, "Commit rules", which `wave-run` tells it to
> read first and on its own. Before, they were only in the launch header in the middle of `wave-run/SKILL.md`, which a
> read cut by Codex's output limit never showed.

## Limits

- Only the commit rules move within reach. Other parts of long skill files can still be cut: in the observed runs, lines
  212–692 and 212–804 of `wave-plan/layout.md`. Not part of this plan.
- A session that does not follow the top paragraph of `SKILL.md` is not caught here; step 5 of the wave still checks
  scope, trailer, byte order mark and subject before the merge.
- The head of a read stays only as far as the limit the model chooses; the new paragraph ends within the first 4000
  bytes of `SKILL.md`, far inside the smallest limit seen (5000 tokens).
- `task-mode.md` must stay short: at most 8000 bytes, about 2000 tokens.
- No change of the launch header, of `wave-auto`, of `layout.md`, of stop codes or of `status_check.py`.

## Acceptance tests

1. `git grep -n "as the header of" skills/wave-run/task-mode.md` prints nothing.
2. Each of these finds at least one line, run one by one with `git grep -n -F -e "<text>" skills/wave-run/task-mode.md`:
   `git add -A`, `generated files`, `Do not switch branches`, `do not push`,
   `<plan> <feature-id> / <task-id>: <short>`, `Wave-Model: <`, `byte order mark`, `Set-Content`, `in English`,
   `Stop git-read-only:`.
3. Every rule of the launch header about committing (from "Everything you write to the repository" to "do not touch other
   worktrees or the main checkout") has its line in "Commit rules" or in the "Task session" item; the report lists them in
   pairs.
4. In a new repository in a folder outside this one, commit once with each form of "Commit rules": `-m` with `-m` body
   and `--trailer`, and `--file` with a message file written as the section says. For both,
   `git log -1 --format="%(trailers:key=Wave-Model,valueonly)"` prints the model and
   `git log -1 -P --format=%h --grep='\A\x{FEFF}'` prints nothing.
5. `wc -c skills/wave-run/task-mode.md` prints at most 8000.
6. `git grep -n "Commit rules" skills/wave-run/SKILL.md` prints two lines, the first with a line number of at most 30, and
   `head -c 4000 skills/wave-run/SKILL.md | grep -c "wave-run/task-mode.md"` prints at least 1.
7. `python skills/wave-plan/scripts/test_status_check.py` → OK; `git diff --check main` → no output.
