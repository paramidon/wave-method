# P1. Roll the skills back to v2.12.0 and re-apply eleven later fixes

User problem: restore the skills, examples, README, CONTRIBUTING, installers and plugin manifests to v2.12.0 and keep
only eleven later fixes · feature F1

## Cause

v2.13.0–v2.15.0 added `wave-auto`, autonomous flow, integration branches, re-plan escalation, the coordinated phases
and the Codex work on top of v2.12.0, mixed in the same commits with small fixes the user wants to keep. A plain
checkout of the tag loses those fixes; a revert of the features is impractical across the 571 commits since the tag.
Every kept fix was written against the v2.13+ text, so none of them can be cherry-picked whole.

## Approach

Restore file by file from the tag (`git checkout v2.12.0 -- <paths>`), delete what the tag does not have
(`git rm -r`), then re-apply each kept fix as the exact text of this file: its wording comes from the kept commit,
minus every part about autonomous flow, coordinated runs, `wave-auto` or Codex permissions and model lookup. Where a
kept commit's hunk applies to the v2.12.0 file unchanged, it is applied with `git apply` ("Evidence" below shows it
does). The work is split by area into three tasks with disjoint files (A, B, C) and a closing task D that writes the
changelog entry and checks the whole result.

Exceptions to "restore to v2.12.0":

- `skills/wave-plan/CHANGELOG.md` keeps every entry and gets one new `- Unreleased — …` entry (section "D. Changelog").
- `.claude-plugin/plugin.json` keeps `"version": "2.15.0"`: the release workflow writes that field and CONTRIBUTING
  forbids editing it by hand; only its `description` goes back to the v2.12.0 text.
- `examples/01-greenfield-todo-cli/` and `examples/02-bugfix-batch/` are not touched: since v2.12.0 example 01
  changed only by the two kept commits `00b0d31` and `64fdda7`, example 02 not at all ("Evidence").
- `docs/images/` is not touched (unchanged since v2.12.0).

## Areas

| Task | Restore from v2.12.0 | Delete | Fixes |
|---|---|---|---|
| A | `skills/wave-run/SKILL.md`, `skills/wave-run/merge.md`, `skills/wave-run/report.md`, `skills/wave-run/task-mode.md` | `skills/wave-run/autonomous.md` | R1–R10, K1–K3, G1 |
| B | `skills/wave-plan/layout.md`, `skills/wave-plan/SKILL.md`, `skills/wave-plan/templates.md`, `skills/wave-plan/scripts/status_check.py`, `skills/wave-plan/scripts/test_status_check.py`, `.github/workflows/release.yml` | `skills/wave-plan/layout-agents.md`, `layout-all-features.md`, `layout-codex.md`, `layout-coordinated.md`, `layout-flow.md`, `layout-integration.md`, `layout-plans.md` (all in `skills/wave-plan/`), `skills/wave-plan/scripts/test_layout.py` | L1–L5, S1 |
| C | `skills/wave-triage/SKILL.md`, `skills/wave-status/SKILL.md`, `examples/README.md`, `README.md`, `CONTRIBUTING.md`, `install.ps1`, `install.sh`, `.claude-plugin/marketplace.json` | `skills/wave-auto/`, `examples/03-autonomous-night-run/`, `docs/rehearsals/` | T1, W1, W2, M1, X1 |
| D | — | — | changelog entry, whole check |

Run the git commands of this file in bash (Git Bash on Windows), never in Windows PowerShell: its pipe and `>`
re-encode text, which breaks `git show … | git apply` on the `✅` characters of the patches.

## A. `skills/wave-run/`

Restore:

```bash
git checkout v2.12.0 -- skills/wave-run/SKILL.md skills/wave-run/merge.md skills/wave-run/report.md skills/wave-run/task-mode.md
git rm -q skills/wave-run/autonomous.md
```

`report.md` gets no fix. Every fix below names the v2.12.0 text it changes; each anchor occurs once in the file.

### R1 · task-mode pointer (`cd84d95`)

In `SKILL.md`, between the paragraph that ends `folder (`wave-plan/layout.md`, "Skill paths").` and the heading
`## Layout`, insert this paragraph, with a blank line before and after it:

```text
**A task-mode session** (arguments `… task <ID>`): read `wave-run/task-mode.md` next, before any other file, whole and
with a command that reads that file alone (read together with long files, its middle can be cut). Its "Commit rules"
cover every commit of such a session, which gets no launch header (step 4).
```

### R2 · parallel limit in "Environment capabilities" (`5841ace`)

Replace the table row

```text
| parallel subagents | one launch group at once | launch the group's tasks one after another; same worktrees and checks |
```

with

```text
| parallel subagents | one launch group at once, up to the parallel limit (`layout.md`, "Environment capabilities") | launch the group's tasks one after another; same worktrees and checks |
```

### R3 · parallel limit in step 4, row "Launch groups" (`5841ace`)

In that row's cell replace `A group launches at once; without parallel subagents, its tasks run one after another
with the same worktrees and checks.` with `A group launches at once, up to the parallel limit; the rest start as
earlier tasks return. Without parallel subagents, its tasks run one after another with the same worktrees and
checks.` The row stays one physical line.

### R4 · step 4, row "Task mode" (`cd84d95`)

Append to that row's cell, after `(`task-mode.md`).`: ` It gets no launch header: `task-mode.md`, "Commit rules",
repeats the header's commit rules, so change both together.` The row stays one physical line.

### R5 · `<plan>` is the slug (`acff5a5`)

Right after the line `(the first line only for a `medium` or `high` task, `layout.md`, "Tier gate"):` (the line
before the launch header's fenced block), insert these two lines, with no blank line before them:

```text
Fill in every `<…>` of the header before launching: `<plan>` is the README header's `slug:` value, never the
project's name, the README title or the plan folder name (`layout.md`, "Names").
```

### R6 · commit rule of the launch header (`c613639`, `47e212d`, `a46eaf6`, `acff5a5`)

Inside the launch header's fenced block, replace the four lines from `Work only in the working folder.` through
`merge, do not push, do not touch other worktrees or the main checkout.` with:

```text
Work only in the working folder. Do not edit anything under plans/. When done, commit your changes on this
branch: add every file you created or changed for the task by name (git add <file> …; never git add -A, git add .
or git commit -a), and never commit generated files (bytecode, caches, build or test output). Use the message
"<plan> <feature-id> / <task-id>: <short>" for every commit, copying its start "<plan> <feature-id> / <task-id>: "
exactly (<plan> is the plan's slug, not the project's name), and end it with one trailer block: a blank line, then
"Wave-Model: <the exact model ID you run on>" and any other trailer (Co-Authored-By …) on the lines right
after it, with no blank line between them. Write the message and every file as UTF-8 without a byte order
mark: commit with git commit -m "<subject>" --trailer "Wave-Model: <model ID>" (one more --trailer per other
trailer, -m "<body>" before them when you need one), or with git commit --file <file> where the file was
written without a mark (bash printf; PowerShell [System.IO.File]::WriteAllText(<path>, <text>)); never write
a message or a file with Windows PowerShell's Set-Content, Out-File or >, which add the mark. Do not switch
branches, do not merge, do not push, do not touch other worktrees or the main checkout.
```

### R7 · scope of every commit (`c613639`)

In step 5 replace the two bullets that start `- Task branch: `git diff --stat feat/<plan>/<feature>...<task branch>``
(three lines) and `- Direct task: `git -C <feature worktree> status --porcelain` is empty` (one line) with:

```text
- **Scope.** List every path that any commit of the task touched, including a file added and removed again:
  task branch `git log --no-merges --name-only --format= feat/<plan>/<feature>..<task branch> | sort -u`;
  direct task `git -C <feature worktree> log --no-merges --name-only --format= H..HEAD | sort -u`. A path is in
  scope when it equals a path in backticks of the task's `Files` cell in the wave file's task table, or lies
  under such a path that ends with `/`; a path under `plans/` is never in scope. Any other path is an
  out-of-scope edit.
- Direct task: `git -C <feature worktree> status --porcelain` shows no change to a tracked file and no untracked
  path that is one of the task's files (otherwise use the fix loop and ask it to commit its files); untracked
  generated files (bytecode, caches) stay uncommitted. `git log H..HEAD` is not empty.
```

The first bullet of step 5 (`- Task branch: `git log feat/<plan>/<feature>..<task branch>` shows the work is
committed. …`) stays.

### R8 · the tier gate reads the trailer with git (`47e212d`)

In step 5 replace the first two lines of the "Tier gate" bullet:

```text
- **Tier gate** (`layout.md`, "Tier gate"): read the `Wave-Model` trailer of every non-merge commit of the task
  (task branch: `feat/<plan>/<feature>..<task branch>`; direct task: `H..HEAD`). A subagent that replied
```

with:

```text
- **Tier gate** (`layout.md`, "Tier gate"): read the `Wave-Model` trailer of every non-merge commit of the task with
  `git log --no-merges --format="%h %(trailers:key=Wave-Model,valueonly)" <range>`
  (task branch: `feat/<plan>/<feature>..<task branch>`; direct task: `H..HEAD`).
  A commit whose line shows no model has no trailer, even when its message shows a `Wave-Model` line outside
  the last paragraph. A subagent that replied
```

The rest of the bullet stays.

### R9 · byte order mark and commit subject checks (`a46eaf6`, `acff5a5`)

In step 5, right after the "Tier gate" bullet and before `- Run the direct task's check command.`, insert:

```text
- **Byte order mark.** `<base>` and `<tip>`: `H` and `HEAD` in the feature worktree for a direct task;
  `git merge-base feat/<plan>/<feature> <task branch>` and the task branch otherwise. The task has a mark when
  `git log --no-merges -P --format=%h --grep='\A\x{FEFF}' <base>..<tip>` prints a commit, or when
  `git grep -I -P -l '^\x{FEFF}' <tip> -- <files>` lists a path that `git grep -I -P -l '^\x{FEFF}' <base> -- <files>`
  does not list (compare the paths after the `<rev>:` prefix), where `<files>` is the output of
  `git diff --name-only --diff-filter=AM <base> <tip>` (no files → no file check). A task with a mark: fix loop —
  rewrite those files without the mark, then `git reset --soft <base>` and commit the task again as one commit as the
  header says; then check it again from the scope bullet.
- **Commit subject.** List `git log --no-merges --format="%h %s" <base>..<tip>` (`<base>` and `<tip>` as in the
  bullet above). After the hash and one space every line must start with `<plan> <feature-id> / <task-id>: `, compared
  character by character, `<plan>` being the README header's `slug:` value. Do not check with `git log --grep`: it
  also matches lines of the body. Another start, when every path of the task is in scope: fix loop —
  `git reset --soft <base>` and commit the task again as one commit as the header says; the request names the exact
  start and `<base>`; then check it again from the scope bullet. A task with an out-of-scope path is never rewritten
  (below).
```

Left out on purpose from `acff5a5`: the sentence about auto-approval and "keeping a task-mode report paragraph"
(both belong to removed features).

### R10 · out-of-scope paths are never cleaned up (`c613639`)

In step 5 replace the bullet

```text
- Out-of-scope edits or unusable direct work: record it in `problems.md` and ask the user. Never
  `git reset --hard` the feature branch without the user's explicit OK; the default undo is
  `git revert --no-edit H..HEAD`.
```

with

```text
- Out-of-scope edits or unusable direct work: one entry in `problems.md`,
  `out of scope: <paths> (<commit hashes>)` for a scope failure, then ask the user. An out-of-scope path is
  never cleaned up instead: no commit that deletes or restores it, no amend or rebase, no fix loop for it. The only undo
  is `git revert --no-edit H..HEAD` for a direct task (never `git reset --hard` the feature branch without the
  user's explicit OK) and leaving a task branch unmerged.
```

### K1 · who reads `task-mode.md` (`b7a2d31`)

In `task-mode.md` replace the line `Read by the `wave-run` coordinator only when `SKILL.md` step 1 says so.` with:

```text
Read by the `wave-run` coordinator when `SKILL.md` step 1 says so, and by a task-mode session as its first file after
`SKILL.md`.
```

### K2 · the task session commits by "Commit rules" (`b7a2d31`)

In the "Task session" bullet replace these five lines

```text
  `README.md`, the wave file and the solution files the prompt names. Do the task from its prompt in the
  prepared worktree, commit there (`<plan> <feature-id> / <task-id>: <short>`, with the trailer
  `Wave-Model: <exact model ID>`), run the check command, write
  nothing under `plans/`, and report the result in the language of the user's messages in this session
  and the next command `/wave-run <plan folder> <N>` · `$wave-run <plan folder> <N>`.
```

with

```text
  `README.md`, the wave file and the solution files the prompt names. Do the task from its prompt in the
  prepared worktree, commit there by "Commit rules" below, run the check command, write nothing under `plans/`, and
  report the result in the language of the user's messages in this session and the next command
  `/wave-run <plan folder> <N>` · `$wave-run <plan folder> <N>`.
```

### K3 · section "Commit rules" (`b7a2d31`, `acff5a5`, `a46eaf6`, `47e212d`, `c613639`)

Append at the end of `task-mode.md`, after the report block's last line (`Problems: …`), with one blank line before
the heading:

```text
## Commit rules

They hold for every commit of a task session, a fix commit and a reworded one included. They are written out here
because a task session cannot rely on seeing the launch header of `SKILL.md` step 4.

- Commit on the branch of the prepared worktree. Do not switch branches, do not merge, do not push, do not touch other
  worktrees or the main checkout.
- Add every file you created or changed for the task by name (`git add <file> …`; never `git add -A`, `git add .` or
  `git commit -a`), and never commit generated files (bytecode, caches, build or test output).
- Subject: `<plan> <feature-id> / <task-id>: <short>`, where `<plan>` is the README header's `slug:` value, never the
  project's name, the README title or the plan folder name — the slug `textkit-slug` gives
  `textkit-slug F1 / A: add slugify helper`, not `textkit F1 / A: …`. After a commit succeeds, read
  `git log -1 --format=%s`; when it does not start `<plan> <feature-id> / <task-id>: `, reword that commit, the one
  just made, keeping its body and trailer block.
- End the message with one trailer block: a blank line, then `Wave-Model: <the exact model ID this session runs on>`
  and any other trailer (`Co-Authored-By: …`) on the lines right after it, with no blank line between them.
- Write the message and every file as UTF-8 without a byte order mark: commit with
  `git commit -m "<subject>" --trailer "Wave-Model: <model ID>"` (one more `--trailer` per other trailer,
  `-m "<body>"` before them when you need one), or with `git commit --file <file>` where the file was written without
  a mark (bash `printf`; PowerShell `[System.IO.File]::WriteAllText(<path>, <text>)`). Never write a message or a
  file with Windows PowerShell's `Set-Content`, `Out-File` or `>`, which add the mark.
- Write code, comments, docs and commit messages in English, even where the existing text is not.
```

Left out on purpose from `b7a2d31`: the Codex `git-read-only` bullet and the section "Fix requests" (removed
features).

### G1 · `merge.md`: rows by ID and `Merged` time from git (`d6d9de9`, `4af0ada`)

Both hunks apply to the v2.12.0 file unchanged (with a line offset). In bash:

```bash
git show d6d9de9 -- skills/wave-run/merge.md | git apply
git show 4af0ada -- skills/wave-run/merge.md | git apply
```

Afterwards, section "Record" of `merge.md` reads, from its first bullet:

```text
- README "Features": a merged feature gets `✅ merged`, an empty `Waiting for` and the short merge hash in
  "Merged"; a rejected one as in "Rejection"; a feature left for later keeps its row.
  Change only the rows of the features this run merged, rejected or recorded, each found by its own `ID` cell,
  never with a replacement that can match another row; afterwards `git diff` of README.md changes no other row.
- The Execution of the wave file of the feature's last wave (the last wave in its "Tasks (wave)" cell) gets one line
  per feature: `Merged <YYYY-MM-DD HH:MM>: <feature-id> <hash>` or `Rejected <YYYY-MM-DD HH:MM>: <feature-id> → I<n>`.
  The time of a `Merged` line is the committer time of the commit its hash names, from
  `git log -1 --format=%cd --date=format:"%Y-%m-%d %H:%M" <hash>`, never a clock reading or an estimate;
  the time of a `Rejected` line is read from the clock (`layout.md`, "Run times").
- New entries: as `SKILL.md` step 8 ("New problems").
```

If `git apply` refuses, make the file read exactly like this by hand.

## B. `skills/wave-plan/` and the release workflow

Restore:

```bash
git checkout v2.12.0 -- skills/wave-plan/layout.md skills/wave-plan/SKILL.md skills/wave-plan/templates.md skills/wave-plan/scripts/status_check.py skills/wave-plan/scripts/test_status_check.py .github/workflows/release.yml
git rm -q skills/wave-plan/layout-agents.md skills/wave-plan/layout-all-features.md skills/wave-plan/layout-codex.md skills/wave-plan/layout-coordinated.md skills/wave-plan/layout-flow.md skills/wave-plan/layout-integration.md skills/wave-plan/layout-plans.md skills/wave-plan/scripts/test_layout.py
```

`SKILL.md` and `templates.md` get no fix here (wave 2 changes `SKILL.md` for P7). The restored `release.yml` no
longer runs `test_layout.py`; that is its only difference from the current file.

### L1 · one trailer block (`47e212d`)

In `layout.md`, "Tier gate", replace the bullet

```text
- **Record.** Every commit of a task ends with the trailer `Wave-Model: <exact model ID>` (after a blank line), and
  the report's final block has the line `Model: <exact model ID>`.
```

with

```text
- **Record.** Every commit of a task ends with one trailer block: a blank line, then `Wave-Model: <exact model ID>`
  and any other trailers (`Co-Authored-By: …`) with no blank line between them, because git reads trailers only
  in the last paragraph, and the report's final block has the line `Model: <exact model ID>`.
```

### L2 · the coordinator reads the trailer with git (`47e212d`)

Replace the bullet

```text
- **Coordinator check, before merging.** `wave-run` reads the trailer of every non-merge commit of the task
  (`git log --no-merges --format="%h %(trailers:key=Wave-Model,valueonly)" <range>`). A missing trailer, an unknown
  model or a model below the task's tier → the work is not accepted (`wave-run` step 5).
```

with

```text
- **Coordinator check, before merging.** `wave-run` reads the trailer of every non-merge commit of the task
  (`git log --no-merges --format="%h %(trailers:key=Wave-Model,valueonly)" <range>`). A line without a model is a missing trailer.
  A missing trailer, an unknown model or a model below the task's tier → the work is not accepted (`wave-run` step 5).
```

### L3 · Codex runs only `low` tasks (index question Q2)

Append one more bullet at the end of "Tier gate", right after the "Coordinator check" bullet:

```text
- **Codex** states no model ID in a session's environment, so a Codex session cannot name its model: it runs only
  `low` tasks, which have no gate line, and stops `tier-mismatch` on a `medium` or `high` one. Run those in an
  environment that states the model ID, such as Claude Code.
```

The tier table of v2.12.0 stays as it is.

### L4 · the parallel limit (`5841ace`)

At the end of "Environment capabilities", after the line `What each skill does when one is missing is in that
skill.`, add a blank line and:

```text
- **Parallel limit**: an environment may cap how many subagents run at once (its tool or configuration says how
  many). Launch at most that many at once and launch the next as one returns; each still gets its own result.
```

### L5 · `merged-fields` in the status check rule (`c613639`, for `d6d9de9`)

In "Statuses", bullet "**Status check**", right after the sentence `…no open entry whose items are all ✅ or ➖.`
insert the sentence ` It also reports `merged-fields` for a feature that is ✅ merged without a `Merged` hash or with
a `Waiting for`, and for a feature that is not ✅ merged but has a `Merged` hash.` (one space before it; the next
sentence, `History (what failed, …`, follows unchanged).

### S1 · `status_check.py` reports a hash on an unmerged feature (`d6d9de9`)

The script and test hunks apply to the v2.12.0 files unchanged. In bash:

```bash
git show d6d9de9 -- skills/wave-plan/scripts | git apply
```

It adds to `check()` of `status_check.py`, right after the existing `merged-fields` check:

```python
                if not merged and row["Merged"]:
                    report(readme, line, "merged-fields",
                           item + " is not ✅ merged but has a Merged hash")
```

and to `test_status_check.py` the test `test_merged_hash_on_unmerged`, with `test_waiting_missing` now replacing the
whole F1 row (`"| F1 | ✅ merged | | abc123 |"` → `"| F1 | ⬜ | | |"`). If `git apply` refuses, make these edits by
hand.

## C. The other skills, examples, docs, README, installers and manifests

Restore:

```bash
git checkout v2.12.0 -- skills/wave-triage/SKILL.md skills/wave-status/SKILL.md examples/README.md README.md CONTRIBUTING.md install.ps1 install.sh .claude-plugin/marketplace.json
git rm -r -q skills/wave-auto examples/03-autonomous-night-run docs/rehearsals
```

`skills/wave-triage/difficulty.md` is the same in both versions and stays.

### T1 · `wave-triage`: the parallel limit (`5841ace`)

In `skills/wave-triage/SKILL.md`, step 4, replace

```text
one read-only subagent per cluster, tier `medium`, all at once where the environment allows parallel
subagents, otherwise one after another. Read-only applies to project code; the only permitted writes
```

with

```text
one read-only subagent per cluster, tier `medium`, all at once up to the parallel limit (`layout.md`,
"Environment capabilities"), otherwise one after another. Read-only applies to project code; the only permitted writes
```

### W1 · `wave-status`: leftovers only from `git worktree list` (`462903f`)

In `skills/wave-status/SKILL.md` replace

```text
- `Leftovers:` task branches or worktrees of waves that are not 🔄; feature worktrees of merged features; a
  tracking branch of an archived plan. Give a suggested cleanup command for each, as described below.
```

with

```text
- `Leftovers:` task branches or worktrees of waves that are not 🔄; feature worktrees of merged features; a
  tracking branch of an archived plan. Give a suggested cleanup command for each, as described below.
  A worktree is a leftover only when `git worktree list --porcelain` lists it, at the path it lists: never take
  a worktree path from a README, a review brief, a wave file or the naming rule of `layout.md`. A listed worktree
  marked `prunable` (its folder is gone) is a leftover with the command `git worktree prune`. A branch is a leftover
  only when `git branch --list` lists it.
```

### W2 · `wave-status`: the cleanup command (`462903f`)

Replace the line `- Leftover worktree: `git worktree remove <absolute worktree path>`.` with:

```text
- Leftover worktree: `git worktree remove <absolute worktree path>`, the path as `git worktree list --porcelain`
  prints it; a `prunable` one: `git worktree prune`.
```

### M1 · plugin description

In `.claude-plugin/plugin.json` change only the value of `"description"` to the v2.12.0 text
`Plan once with a strong model, execute in parallel with cheaper ones, merge only what is finished: wave-triage, wave-plan, wave-run and wave-status skills.`;
keep `"version": "2.15.0"` and every other field. The file stays valid JSON
(`python -c "import json; json.load(open('.claude-plugin/plugin.json', encoding='utf-8'))"`).

### X1 · README: Codex runs only `low` tasks (index question Q2)

In `README.md`, section "Limitations", right after the bullet that starts `- **Model names** in the tier table`,
insert:

```text
- **Codex runs only `low` tasks.** Codex does not tell a session which model it runs on, so a task session there
  cannot pass the tier gate of a `medium` or `high` task (`skills/wave-plan/layout.md`, "Tier gate"); run those from
  Claude Code.
```

## D. Changelog

Insert this entry into `skills/wave-plan/CHANGELOG.md` right before the line that starts `- v2.15.0 (2026-11-29)`,
as the first entry of the list (the paragraph above the list stays):

```text
- Unreleased — breaking, the next release is v3.0.0. The skills go back to v2.12.0. Removed: `wave-auto` with its
  navigator; autonomous flow with `wave-run/autonomous.md`, integration branches, `integration/all-features` and
  claim refs; the flow switch and re-plan escalation; the coordinated phases of `wave-triage`; the Codex permission
  profile and model lookup; the split of `layout.md` into `layout-*.md` with `test_layout.py`; example 03 and the
  rehearsal docs under `docs/rehearsals/`. Why: since v2.13.0 the skills had grown too complex to follow, and
  `wave-auto` still did not finish a night unattended. Kept from v2.13.0–v2.15.0: a task adds its own files by name
  and never commits generated files; `wave-run` checks every commit of a task for out-of-scope paths and never cleans
  them up with a new commit; `Wave-Model` sits in one trailer block with any other trailer, and the tier gate reads it
  with git; a wave file's `Merged` time comes from the merge commit; `status_check.py` reports a `Merged` hash on a
  feature that is not ✅ merged (`merged-fields`); every skill launches at most the environment's parallel limit of
  subagents at once; the fixes to example 01; task commits and files without a byte order mark; the check of the
  commit subject `<plan> <feature-id> / <task-id>: `; the task-mode "Commit rules"; `wave-status` takes leftover
  worktrees only from `git worktree list`. A Codex session cannot name its model, so it runs only `low` tasks.
```

Wave 2 appends one sentence about P7 to the end of this entry (`solutions/P7-slice-first-cutting.md`, "Changelog").

## Limits

- Nothing under `plans/` changes; archived plans stay as history.
- No kept fix brings back a mention of `wave-auto`, autonomous flow, integration branches, claim refs, coordinated
  runs or the Codex model lookup.
- A text block of this file is inserted verbatim: same words, same line breaks, same indentation. Table rows stay
  one physical line each.

## Acceptance tests

Paths searched by the checks: `skills examples README.md CONTRIBUTING.md install.ps1 install.sh .claude-plugin
.github docs`, always without `skills/wave-plan/CHANGELOG.md`; never the whole repository.

1. `git ls-files skills | cut -d/ -f2 | sort -u` prints exactly `wave-plan`, `wave-run`, `wave-status`,
   `wave-triage`.
2. `git grep -n -i -E 'wave-auto|autonomous|integration/|integration branch|all-features|claims/|coordinated|navigator|model lookup' -- skills examples README.md CONTRIBUTING.md install.ps1 install.sh .claude-plugin .github docs ':!skills/wave-plan/CHANGELOG.md'`
   prints nothing.
3. `python skills/wave-plan/scripts/test_status_check.py` → `Ran 21 tests`, `OK`.
4. `python skills/wave-plan/scripts/status_check.py examples/01-greenfield-todo-cli` and the same for
   `examples/02-bugfix-batch` print nothing and exit 0.
5. `git diff --name-only v2.12.0 -- skills examples README.md CONTRIBUTING.md install.ps1 install.sh .claude-plugin .github docs`
   lists exactly these 16 paths (after wave 1; wave 2 adds `skills/wave-plan/SKILL.md`): `.claude-plugin/plugin.json`,
   `README.md`, the five files of `examples/01-greenfield-todo-cli/` (`README.md`, `solutions/P2-cli-commands.md`,
   `solutions/lite.md`, `waves/w01.md`, `waves/w02.md`), `skills/wave-plan/CHANGELOG.md`, `skills/wave-plan/layout.md`,
   `skills/wave-plan/scripts/status_check.py`, `skills/wave-plan/scripts/test_status_check.py`,
   `skills/wave-run/SKILL.md`, `skills/wave-run/merge.md`, `skills/wave-run/task-mode.md`,
   `skills/wave-status/SKILL.md`, `skills/wave-triage/SKILL.md`.
6. `git diff v2.12.0 -- .claude-plugin/plugin.json` changes only the `version` line (`2.11.0` → `2.15.0`).
7. Each kept fix is present — `git grep -c -F '<marker>' -- <file>` prints a count of at least 1:

   | File | Markers |
   |---|---|
   | `skills/wave-run/SKILL.md` | `**A task-mode session**` · `up to the parallel limit` · `It gets no launch header` · `Fill in every` · `add every file you created or changed for the task by name` · `**Scope.**` · `A commit whose line shows no model has no trailer` · `**Byte order mark.**` · `**Commit subject.**` · `never cleaned up instead` |
   | `skills/wave-run/task-mode.md` | `## Commit rules` · `by "Commit rules" below` · `as its first file after` |
   | `skills/wave-run/merge.md` | `Change only the rows` · `committer time of the commit its hash names` |
   | `skills/wave-plan/layout.md` | `one trailer block` · `A line without a model is a missing trailer` · `**Codex** states no model ID` · `**Parallel limit**` · `for a feature that is not ✅ merged but has a` |
   | `skills/wave-plan/scripts/status_check.py` | `is not ✅ merged but has a Merged hash` |
   | `skills/wave-triage/SKILL.md` | `up to the parallel limit` |
   | `skills/wave-status/SKILL.md` | `prunable` |
   | `README.md` | `**Codex runs only` |
   | `skills/wave-plan/CHANGELOG.md` | `Unreleased — breaking, the next release is v3.0.0.` |

8. `git diff --check v2.12.0 -- skills examples README.md CONTRIBUTING.md .claude-plugin .github` prints nothing.

## Evidence (planning, 2026-12-05)

Run in this session against `main` at `d9b756d`:

- `git log --format=%h v2.12.0..HEAD -- examples/01-greenfield-todo-cli` → `00b0d31`, `64fdda7` only;
  `git diff v2.12.0 HEAD -- examples/02-bugfix-batch` → empty. Example 01 at `main` is v2.12.0 plus exactly the two
  kept commits.
- v2.12.0's `skills/wave-plan/scripts` extracted to a scratch folder, `git apply` of
  `git show d6d9de9 -- skills/wave-plan/scripts` → "Hunk #1 succeeded at 114 (offset -35 lines)", "Hunk #1 succeeded
  at 73 (offset -55 lines)"; `python -B skills/wave-plan/scripts/test_status_check.py` → `Ran 21 tests`, `OK`.
- v2.12.0's `skills/wave-run/merge.md`: `git apply` of the `merge.md` hunks of `d6d9de9`, then of `4af0ada` →
  "Applied patch skills/wave-run/merge.md cleanly" both times; the result is the text quoted in G1.
- v2.12.0's `skills/wave-status/SKILL.md`: `git apply --check` of `462903f` → "patch does not apply" (its context holds
  autonomous-flow lines), hence the exact texts W1 and W2.
- `git grep -i -E 'wave-auto|autonomous|integration/|integration branch|all-features|claims/' v2.12.0 -- skills examples README.md CONTRIBUTING.md install.ps1 install.sh .claude-plugin .github docs ':!skills/wave-plan/CHANGELOG.md'`
  → empty.
- `main`: `test_status_check.py` → 46 tests OK, `test_layout.py` → 7 tests OK, `status_check.py` on the three examples
  → exit 0: no known failures.
- A detached scratch worktree of `main`, removed afterwards: the restore commands of A, B and C plus G1 and S1, run in
  bash → `test_status_check.py` OK, `status_check.py` on both remaining examples exit 0, `git ls-files skills` → the
  four skill folders, and `git diff --name-only v2.12.0 -- …` → 10 of the 16 paths of acceptance test 5 (the other six
  come from the text fixes R1–R10, K1–K3, L1–L5, T1, W1, W2 and X1).
