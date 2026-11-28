# P4. Task commits and files start with a byte order mark

User problem: a task commit subject and the task's new files start with U+FEFF, and the wave merged them (I7) ·
feature F1

## Cause

- The launch header (`skills/wave-run/SKILL.md:239-264`) says which message to use, not how to write it. In R1 the
  task subagent (`gpt-6-luna`, Codex on Windows) wrote the message with Windows PowerShell 5.1
  `Set-Content -Encoding utf8` and committed it with `git commit --file`; the same cmdlet wrote both new `.py` files.
  Windows PowerShell 5.1 writes UTF-8 with a byte order mark, and git keeps it as the first character of the subject.
- Step 5 of `wave-run` checks scope, tier gate and the check command, nothing about the mark, so the wave merged it.
  `layout.md`, "Auto-approval", condition 4 and `wave-run/task-mode.md:29-30` match subjects from their first
  character (`<plan> <feature-id> / <task-id>: …`), so such a commit is invisible to them.

## Approach

Prevent it in the header, catch it in step 5. The header names two ways that write no mark in any shell: `-m` for the
subject (and body) with `--trailer` for the trailers, or a message file written without a mark. Step 5 runs two git
commands that work the same in bash and PowerShell (git's own PCRE, no shell byte escapes) and sends a task with a
mark to its fix loop, which squashes the task's commits into one clean commit with `git reset --soft`.

Not chosen: stripping the mark in the coordinator (it would rewrite a task's commit outside the fix loop); matching
subjects with an optional mark everywhere (the files would still carry it).

## Edits (task G)

A block between lines of five tildes is the text to insert, without the tilde lines; keep its line breaks. Both edits
are in `skills/wave-run/SKILL.md`.

### R1. Step 4, the launch header

Inside the fenced header, replace the two lines

```
"Wave-Model: <the exact model ID you run on>" and any other trailer (Co-Authored-By …) on the lines right
after it, with no blank line between them. Do not switch branches, do not
```

with

~~~~~
"Wave-Model: <the exact model ID you run on>" and any other trailer (Co-Authored-By …) on the lines right
after it, with no blank line between them. Write the message and every file as UTF-8 without a byte order
mark: commit with git commit -m "<subject>" --trailer "Wave-Model: <model ID>" (one more --trailer per other
trailer, -m "<body>" before them when you need one), or with git commit --file <file> where the file was
written without a mark (bash printf; PowerShell [System.IO.File]::WriteAllText(<path>, <text>)); never write
a message or a file with Windows PowerShell's Set-Content, Out-File or >, which add the mark. Do not switch
branches, do not
~~~~~

### R2. Step 5, a new bullet right after the "Tier gate" bullet

Insert this bullet between the bullet that starts `- **Tier gate**` and the bullet that starts
`- Run the direct task's check command.`:

~~~~~
- **Byte order mark.** `<base>` and `<tip>`: `H` and `HEAD` in the feature worktree for a direct task;
  `git merge-base feat/<plan>/<feature> <task branch>` and the task branch otherwise. The task has a mark when
  `git log --no-merges -P --format=%h --grep='\A\x{FEFF}' <base>..<tip>` prints a commit, or when
  `git grep -I -P -l '^\x{FEFF}' <tip> -- <files>` lists a path that `git grep -I -P -l '^\x{FEFF}' <base> -- <files>`
  does not list (compare the paths after the `<rev>:` prefix), where `<files>` is the output of
  `git diff --name-only --diff-filter=AM <base> <tip>` (no files → no file check). A task with a mark: fix loop —
  rewrite those files without the mark, then `git reset --soft <base>` and commit the task again as one commit as the
  header says; then check it again from the scope bullet.
~~~~~

## Limits and invariants

- A file that already had a mark at `<base>` is not the task's doing and is not flagged.
- `git reset --soft` is used only by the task itself in its fix loop, on its own commits after `<base>`; never on a
  merged commit, never `--hard`.
- The header stays one fenced block; nothing else in it changes.

## Acceptance tests

1. `git grep -n "without a byte order" skills/wave-run/SKILL.md` prints one line, inside the launch header.
2. `git grep -n "Byte order mark" skills/wave-run/SKILL.md` prints one line, in step 5 after the "Tier gate" bullet.
3. `git grep -n "Set-Content" skills/wave-run/SKILL.md` prints one line (the R1 warning).
4. A scratch repository outside every repository (`git init`, one seed commit `S`, then one commit whose subject and
   new file start with U+FEFF, written with `printf '\xef\xbb\xbf…'`): the R2 log command over `S..HEAD` prints that
   commit; the two `git grep` commands list the file at `HEAD` and not at `S`. After `git reset --soft S`, the file
   rewritten without the mark and `git commit -m "<subject>" --trailer "Wave-Model: x"`, both print nothing, and
   `git log -1 --format="%(trailers:key=Wave-Model,valueonly)"` prints `x`.
5. Rehearsal (task I, R1b): see `solutions/P3-codex-stop-verbatim.md`, "Rehearsal re-run (task I)".

## Evidence (re-plan 2026-11-28, round 2)

Disputed assumption of I7: a task subagent told only which subject to use writes a plain one, and a mark could not
pass step 5. Both were tested by running, in a scratch repository (Windows PowerShell 5.1.26100, git 2.52.0.windows.1).

- `Set-Content -Path msg1.txt -Value $msg -Encoding utf8` then `git commit --file msg1.txt`: the file starts with
  bytes `239,187,191`, and `git log --format=%s` gives the subject the bytes `EF BB BF` first. `Set-Content … -Encoding
  utf8` on `a.py`, `Out-File -Encoding utf8` and `>` all wrote `239,187,191` too. The `Wave-Model` trailer is still read.
- `[System.IO.File]::WriteAllText(<path>, <text>)` (no encoding argument) wrote no mark (`116,101,120` = `tex`), and
  `git commit --file` of it gives a plain subject.
- `git commit -m "textkit-slug F1 / A: trailer option — test" -m "Body line." --trailer "Wave-Model: gpt-6-luna"
  --trailer "Co-Authored-By: Probe <…>"` in Windows PowerShell 5.1: the commit object holds the subject with its em
  dash intact, the body, and both trailers in one paragraph; `%(trailers:key=Wave-Model,valueonly)` prints
  `gpt-6-luna`; no mark. (Two separate `-m` for two trailers would make two paragraphs, and only the last is read as
  trailers: that is why the header uses `--trailer`.)
- Detection, run from PowerShell: `git log --no-merges -P --format=%h --grep='\A\x{FEFF}' <S>..HEAD` printed exactly the
  marked commit; `git grep -I -P -l '^\x{FEFF}' HEAD -- <changed files>` printed `HEAD:a.py`. The byte forms
  (`\xEF\xBB\xBF`) find nothing in git's UTF-8 PCRE mode, and `git log -P -G` is refused (`invalid regex`), so the R2
  commands use `\x{FEFF}`.
- Repair: `git reset --soft <S>`, a message written with `WriteAllText`, `git commit --file`: the marked-subject count
  over `S..HEAD` became 0 and the trailer was read.
- This repository: `git grep -I -P -l '^\x{FEFF}' main -- .` lists nothing, and no commit of any branch has a marked
  subject, so the step 5 check flags nothing that is already here.

Not verifiable by running here: whether a Codex task subagent follows the new header line; R1b of task I runs it, and
the step 5 check catches a mark either way.
