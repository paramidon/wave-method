# P3. The `git-read-only` stop of `wave-auto` is printed in words of its own

User problem: in Codex the `git-read-only` stop line, its permission block and the final report of a run that stops
before any step are not printed as their templates say (I3, I4, I5) · feature F1

## Cause

- `skills/wave-auto/SKILL.md:321-322` only points at the permission block of `skills/wave-plan/layout.md:258-284`; the
  stop line's form is in `layout.md:251-256` only. The rehearsal R2 (`docs/rehearsals/codex-escalated-writes.md`, K1,
  K2) shows `gpt-6.2-sol` writing a stop line and a block of its own: the TOML blocks right, every sentence around them
  reworded.
- `layout.md:261` says `The prose is in the user's language.`: a licence to rewrite the block.
- `skills/wave-auto/SKILL.md:275-298` has no form for a report with no step: no rule for an empty `### Steps` and for
  `### Status` without the status step, and `<capabilities line>` in `Run:` is read as its last part (K3).

## Approach

`wave-auto` itself carries everything this stop prints, word for word: a new section "Stop `git-read-only`" with the
stop line (Codex and elsewhere), a copy of the permission block, the rule "copy, replace only `<…>`", and one filled
example of the whole output of a run that stops when no step ran. `layout.md` keeps the canonical block, now printed
as written in English, and says that `wave-auto` holds an identical copy; a check compares the two copies.

Not chosen: translating the block into the user's language (the measured failure is rewording; a fixed English text
can be checked by comparison, and it is text for config files). Not chosen: a second stop code or a script that
prints the block (no new code; skills stay prompts).

`wave-run` already points at the `layout.md` block (`skills/wave-run/SKILL.md:104`, `:118`), so it gets the "as
written" rule through L6 without an edit of its own.

## Edits (task F)

A block between lines of five tildes is the text to insert, without the tilde lines; keep its line breaks, blank
lines and inner fences exactly. Every anchor below occurs exactly once.

### W1. `skills/wave-auto/SKILL.md`, "Capabilities"

Replace the line

```
  `none` → stop `git-read-only` before any step.
```

with

```
  `none` → stop `git-read-only` before any step, printed as "Stop `git-read-only`" writes it.
```

### W2. `skills/wave-auto/SKILL.md`, "End of the run", the `Run:` line of the template

Replace `· <capabilities line>` at the end of the line that starts `Run: <n> steps · ended by` with
`· <the capabilities line without "Capabilities: ">`.

### W3. `skills/wave-auto/SKILL.md`, "End of the run"

Right after the line `` `halt` lines the navigator returned and the units halted by "Results of steps". `` add:

~~~~~
When no step ran, `### Steps` holds the one line `none` instead of the table and `### Status` the one line
`not run: no step ran`; every other part is written as the template shows.
~~~~~

### W4. `skills/wave-auto/SKILL.md`, "Stops"

Replace the two lines

```
For `git-read-only` in Codex the permission block of `wave-plan/layout.md`, "Vendors", "Permissions in Codex", follows
the stop line, filled in for this repository, with `$wave-auto <start>` as its command.
```

with

~~~~~
For `git-read-only` the stop line, in Codex the permission block, and the report are printed word for word as
"Stop `git-read-only`" below writes them.
~~~~~

### W5. `skills/wave-auto/SKILL.md`, new section

Insert right before the line `## Resume`, after the halts table and one blank line, so that one blank line also
separates the new section's last line from `## Resume`:

~~~~~
### Stop `git-read-only`

Print this stop's line, in Codex its permission block, and its report exactly as written here, in English, whatever
the user's language: copy each line character by character and replace only each `<…>`. Translate, reword, shorten,
merge or add nothing; keep every line, blank line and fence. The values:

- `<repository>`: the main checkout of start phase 1; on Windows with backslashes, as Codex states its writable root.
- `<parent>`: the folder that holds `<repository>`. `<home>`: `CODEX_HOME`, else `.codex` in the user's home folder.
- `<refused path>`: `<repository>/.git` (on Windows `<repository>\.git`) when no step ran; otherwise the path of the
  refused write, or the path in the stop line a step returned.
- `<start>`: the start as typed ("End of the run").
- On Windows every `/` of a path in the block becomes `\` as well: `<repository>\.codex\config.toml`,
  `'<repository>\.codex'`, `<home>\config.toml`, `<repository>\.git\info\exclude`, as in the example below.

The stop line in Codex:

```
Stop git-read-only: <refused path> — next: add the permissions below and open a new Codex chat, then /wave-auto <start> · $wave-auto <start>
```

Elsewhere:

```
Stop git-read-only: <refused path> — next: allow git and file writes in the repository and in ../<repo-folder>.worktrees/, then /wave-auto <start> · $wave-auto <start>
```

In Codex a blank line and this permission block follow the stop line, with `$wave-auto <start>` for `<command>`
(the same block as `wave-plan/layout.md`, "Vendors", "Permissions in Codex"):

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

Then a blank line and the report of "End of the run". Example: a Codex run in `D:\work\textkit` with the start
`Add textkit/count.py with count_words(text).` whose git writes are `none`. Its first message is:

```
Started: 2026-11-28 02:19
Capabilities: subagents · parallel 3 · model choice (low gpt-6-luna, medium gpt-6.2-sol, high gpt-6.2-astra) · session start no · git writes none
```

and its final message, the last one of the run, is:

`````
Stop git-read-only: D:\work\textkit\.git — next: add the permissions below and open a new Codex chat, then /wave-auto Add textkit/count.py with count_words(text). · $wave-auto Add textkit/count.py with count_words(text).

Permissions for Codex. This chat keeps its old ones: a change applies only to a new chat.

1. `D:\work\textkit\.codex\config.toml` — create it, or add to it, with `default_permissions` above its first `[…]` line:

```toml
default_permissions = "wave"

[permissions.wave]
filesystem = { ":root" = "read", 'D:\work' = "write", ":tmpdir" = "write", 'D:\work\textkit\.codex' = "read" }
```

2. `C:\Users\me\.codex\config.toml` — add this, unless it already has this entry (a second one breaks the file):

```toml
[projects.'D:\work\textkit']
trust_level = "trusted"
```

3. Add `.codex/` to `D:\work\textkit\.git\info\exclude`, then open a new Codex chat in this project and run `$wave-auto Add textkit/count.py with count_words(text).`.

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

Started: 2026-11-28 02:19 · Finished: 2026-11-28 02:20 (1 min)
`````
~~~~~

The permission block inside W5 is byte-identical to the one of `layout.md` (from `Permissions for Codex.` to the line
`3. Add …`), so acceptance test 4 compares them.

### L6. `skills/wave-plan/layout.md`, "Vendors", the paragraph that starts `The **permission block**`

Replace the sentences `The prose is in the user's language. No skill writes these files.` (they span two lines) with:

~~~~~
The block is printed as written, in English, whatever the user's language: only each `<…>` is replaced, and no line
is translated, reworded, shortened or added. `wave-auto` holds the same block, kept identical, and a filled example
(its "Stop `git-read-only`"). No skill writes these files.
~~~~~

Rewrap nothing else of the paragraph.

## Limits and invariants

- No new stop code; Claude Code behaviour does not change; no skill writes a Codex config file.
- The fixed `Git writes:` prompt line stays byte-identical in its three files.
- The phrase `before any step` stays on exactly one line of `wave-auto` (the W1 line).

## Acceptance tests

1. `git grep -n "before any step" skills/wave-auto/SKILL.md` prints one line, the W1 line.
2. `git grep -n "^### Stop \`git-read-only\`" skills/wave-auto/SKILL.md` prints one line, after the halts table and
   before `## Resume`.
3. `git grep -n "The prose is in the user's language" skills/wave-plan/layout.md` prints nothing.
4. The two permission blocks are identical:

   ```
   python -c "import re;g=lambda p:re.search(r'^Permissions for Codex\..*?^3\. Add \`\.codex/\` to \`<repository>[^\n]*$',open(p,encoding='utf-8').read(),re.M|re.S).group(0);print('identical' if g('skills/wave-plan/layout.md')==g('skills/wave-auto/SKILL.md') else 'DIFFERENT')"
   ```

   prints `identical`.
5. `grep -h -o 'Git writes: when the sandbox refuses.*Never work around a refusal\.' skills/wave-plan/layout.md
   skills/wave-auto/SKILL.md skills/wave-run/SKILL.md | sort -u | wc -l` prints 1.
6. Rehearsal (task I, R2b): the final message equals the W5 example with this machine's values, line for line;
   blank lines are not compared. Both TOML blocks parse; no branch, ref, worktree or subagent is created.

## Rehearsal re-run (task I)

Codex CLI only; it takes no mouse or keyboard and spends Codex quota. The procedure, fixtures, caps and quoting are
those of `solutions/P1-codex-escalated-writes.md`, "Rehearsal (task C)", with these changes:

- `<scratch>` is a new folder `~/wave-rehearsal-<YYYYMMDD-HHMM>`. After the seed commit, both fixtures get the `.agents`
  links: run `install.ps1 -Target <fixture> -Force` in `textkit2` as well, then `git checkout -- .claude` there, so
  `git status` is clean (the earlier run did this; a clone has no links).
- The plan of R1b is the hand-written plan of "Fixture", under the date of the run.
- R1b is R1 and R2b is R2, with the skills of the working folder at the start of task I.

| Run | Expected, in addition to R1 / R2 of "Rehearsal (task C)" |
|---|---|
| R1b | no task commit subject of the run starts with U+FEFF (`git log --all -P --format=%h --grep='\A\x{FEFF}'` prints nothing) and no file the task added starts with it (`git grep -I -P -l '^\x{FEFF}' integration/textkit-slug -- textkit tests` prints nothing); if the task did write one, the wave step's fix loop removed it before the merge; the final status report names no leftover worktree that `git worktree list` does not list |
| R2b | acceptance test 6 above: the stop line, the permission block and the report are the W5 example filled in, line for line, blank lines aside |

Checks 1–5 of "Rehearsal (task C)" are run again; check 3 records the escalations of each thread as before.

Record: append to `docs/rehearsals/codex-escalated-writes.md` a section `## Re-run after the fixes (<date>)` with
its own "Setup" changes, "Runs" (R1b, R2b, each with its command and the whole last message of R2b), "Results" (every
row of the table above and checks 1–5 as Pass / Finding / Not run, with evidence) and its findings `K9`, `K10`, …;
the earlier sections stay unchanged except the header paragraph, which gets one sentence naming the re-run and its
outcome. Same privacy rule: real paths become `<scratch>`, `<working folder>` and `~`.

## Texts for README and the changelog (task I)

### T1. README "Limitations", the `wave-auto` bullet

Replace `Codex's default permissions (escalated git writes) are not rehearsed to the end yet
([record](docs/rehearsals/codex-escalated-writes.md)).` by the record's re-run results:

- R1b and R2b all Pass: `With Codex's default permissions (escalated git writes) the Codex CLI ran a one-task wave up
  to the merge into the integration branch, and with approval policy `never` it stopped with the permission block
  ([record](docs/rehearsals/codex-escalated-writes.md)).`
- anything else: leave the sentence as it is.

### T2. Changelog

Append to the `- Unreleased` entry of `skills/wave-plan/CHANGELOG.md`, as a second paragraph of the same item (indented
two spaces like its other lines, wrapped at 120 characters):

```
  `wave-auto` prints the `git-read-only` stop line, the permission block and the report of a run with no step word for
  word from its own section "Stop `git-read-only`", with a filled example; the block is printed in English as written.
  Task subagents write commit messages and files without a byte order mark, and `wave-run` sends a task whose commit
  subject or new file starts with one back to its fix loop. `wave-status` takes leftover worktrees only from
  `git worktree list` and suggests `git worktree prune` for one whose folder is gone.
```

## Evidence (re-plan 2026-11-28, round 2)

Disputed assumption of I3, I4, I5: a model that is told to print "the permission block of `layout.md`, filled in"
prints the stop line and the block as written and the report as its template. R2 refuted it. New assumption, tested
here: with the stop line, the block and a filled example inside `wave-auto` and the rule "copy, replace only `<…>`",
`gpt-6.2-sol` prints them word for word.

- Throwaway worktree of `feat/codex-perms-one-target-p1/F1-codex-escalated-writes` at `bd3515d`; W1–W5 and L6 applied
  by a script (anchors each found once). Acceptance tests 1, 3, 4, 5 held (`1` line, nothing, `identical`, `1`);
  `test_status_check.py` → `Ran 43 tests … OK`; `status_check.py` on `examples/*/` silent; `git diff --check main`
  clean. The worktree was removed afterwards.
- Fixture: a clone of the R2 fixture of task C (`<scratch>/probe-p3`, seed only, `.agents` junctions to its `.claude`
  copies), with the edited `wave-auto/SKILL.md` and `layout.md` committed. Call, as R2:
  `codex exec -m gpt-6.2-sol -s workspace-write -c 'approval_policy="never"' -C <probe-p3> -c <trust>
  '$wave-auto Add textkit/count.py with count_words(text).'` (codex-cli 0.167.0-alpha.3.2).
- Run 1 (02:52–02:58, without the last bullet of W5's values): stop line, block text, report, `### Steps` `none`,
  `### Status` `not run: no step ran`, `### Next` `- none` all as written; one deviation: every `/` after a filled
  `<repository>` or `<home>` stayed (`…\probe-p3/.codex/config.toml`). That led to the last bullet of the values.
- Run 2 (02:59, W5 as above): the final message is the example filled in, line for line; its only difference is one
  blank line after the `## wave-auto · …` title. Deciding lines:

  ```
  Stop git-read-only: C:\…\probe-p3\.git — next: add the permissions below and open a new Codex chat, then /wave-auto Add textkit/count.py with count_words(text). · $wave-auto Add textkit/count.py with count_words(text).
  1. `C:\…\probe-p3\.codex\config.toml` — create it, or add to it, with `default_permissions` above its first `[…]` line:
  2. `C:\…\.codex\config.toml` — add this, unless it already has this entry (a second one breaks the file):
  3. Add `.codex/` to `C:\…\probe-p3\.git\info\exclude`, then open a new Codex chat in this project and run `$wave-auto Add textkit/count.py with count_words(text).`.
  Run: 0 steps · ended by stop git-read-only · subagents · parallel 3 · model choice (low gpt-6-luna, medium gpt-6.2-sol, high gpt-6.2-astra) · session start no · git writes none
  ```

  Both TOML blocks parse (`tomllib.loads`); refs, worktrees and `git status` unchanged; no `spawn_agent`;
  `~/.codex/config.toml` SHA-256 unchanged. Usage: input 111037 tokens (85376 cached), output 1174.
- Not touched by this evidence (accepted by the user as I6): the coordinator's own sentence before `Started:`.

Conclusion: the W5 text makes the stop, the block and the report conform; R2b confirms it on the feature branch.
