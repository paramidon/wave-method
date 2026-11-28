# P1. A task commit subject can name the project instead of the plan slug
User problem: a Codex task committed `textkit F1 / A: add slugify helper` where the plan slug is `textkit-slug`, and the
wave step merged it; auto-approval condition 4 picks a task's commits by that subject · feature F1

## Cause

Two gaps together.

1. Nothing checks the subject. `wave-run/SKILL.md` step 5 checks scope, the `Wave-Model` trailer of every commit and
   the byte order mark, but not the subject. `wave-plan/layout.md`, "Auto-approval", condition 4 looks only at commits
   whose subject starts `<plan> <feature-id> / <task-id>:`, so a commit named otherwise is skipped there.
2. `<plan>` can reach a task without its meaning. It is defined in `wave-plan/layout.md`, "Names" (the README header's
   `slug:`). The launch header (`wave-run/SKILL.md` step 4) and `wave-run/task-mode.md` use the placeholder without
   saying what it is.

Evidence, from the rollout of the rehearsal's task agent (`docs/rehearsals/codex-escalated-writes.md`, "Re-run after
the fixes (2026-11-28)", R1b, finding K9; read on 2026-11-28 from `~/.codex/sessions`):

- The task ran in task mode (the wave file of that run says `Waiting: task mode A`), as every task of a `wave-auto` run
  does. So it never got the launch header from a coordinator.
- Codex cut its reads of `wave-run/SKILL.md` and `wave-plan/layout.md` at its output limit. What it did see: the format
  `<plan> <feature-id> / <task-id>: <short>` (`task-mode.md`) and the README with `slug: textkit-slug`. What it did not
  see: the launch header (`Use the message` is absent from every output) and the definition of `<plan>`.
- It then committed `textkit F1 / A: add slugify helper`: the project's name, from the README title "textkit: slug
  function" and the prompt's "Project: textkit".

So putting the slug into the launch header (the proposal recorded with the finding) is not enough by itself: the
observed task did not use that header.

## Approach

- Say what `<plan>` is where the commit is written: in the launch header, which the coordinator fills in, and in
  `task-mode.md`, which a task-mode session reads (it is short, and its commit line did reach the observed task).
- Check the subject in step 5, before the merge. Step 5 runs for subagent tasks and, at the resume, for task-mode tasks,
  so it covers both paths even when a task ignores the text.
- Repair like the byte order mark: the task commits again, one commit, in the fix loop.

Not chosen: widening condition 4 to every commit with a `Wave-Model` trailer. The coordinator's own integration fixes
and merge commits are on the feature branch without a task subject, and a wrongly named commit no longer reaches it.

## Edits

### `skills/wave-run/SKILL.md`, step 4

After the paragraph that ends before the header's code block (it starts `Model = the task's complexity tier.`) add this
sentence to that paragraph:

> Fill in every `<…>` of the header before launching: `<plan>` is the README header's `slug:` value, never the
> project's name, the README title or the plan folder name (`layout.md`, "Names").

In the header, replace

```
or git commit -a), and never commit generated files (bytecode, caches, build or test output). Use the message
"<plan> <feature-id> / <task-id>: <short>", ending with one trailer block: a blank line, then
```

with

```
or git commit -a), and never commit generated files (bytecode, caches, build or test output). Use the message
"<plan> <feature-id> / <task-id>: <short>" for every commit, copying its start "<plan> <feature-id> / <task-id>: "
exactly (<plan> is the plan's slug, not the project's name), and end it with one trailer block: a blank line, then
```

The lines after it stay as they are.

### `skills/wave-run/SKILL.md`, step 5

A new bullet right after the **Byte order mark** bullet:

```
- **Commit subject.** List `git log --no-merges --format="%h %s" <base>..<tip>` (`<base>` and `<tip>` as in the
  bullet above). After the hash and one space every line must start with `<plan> <feature-id> / <task-id>: `, compared
  character by character, `<plan>` being the README header's `slug:` value. Auto-approval picks a task's commits by
  this start (`layout.md`, "Flow", "Auto-approval", condition 4), so a commit named otherwise escapes it. Do not check
  with `git log --grep`: it also matches lines of the body. Another start, when every path of the task is in scope:
  fix loop — `git reset --soft <base>` and commit the task again as one commit as the header says, keeping a task-mode
  report paragraph; the request names the exact start and `<base>`; then check it again from the scope bullet. A task
  with an out-of-scope path is never rewritten (below).
```

### `skills/wave-run/task-mode.md`

A new sub-item of the "Task session" item, right after the sub-item that starts "Otherwise do the task from its
prompt":

```
  - Commit subject: `<plan>` is the README header's `slug:` value, never the project's name, the README title or the
    plan folder name — the slug `textkit-slug` gives `textkit-slug F1 / A: add slugify helper`, not `textkit F1 / A: …`.
    After a commit succeeds, read `git log -1 --format=%s`; when it does not start `<plan> <feature-id> / <task-id>: `,
    reword that commit, the one just made, keeping its body and trailer block.
```

"After a commit succeeds" matters: after a refused commit, `git log -1` shows an earlier commit that must not be
reworded.

### `skills/wave-plan/CHANGELOG.md`

Append to the `- Unreleased` item, as its last sentence:

> `wave-run` sends a task whose commit subject does not start `<plan> <feature-id> / <task-id>: ` back to its fix loop,
> and the launch header and task mode say that `<plan>` is the plan's slug, not the project's name.

## Limits

- The check reads the subject only; a body line with the right text does not satisfy it.
- A subject that starts with a byte order mark fails both this check and the mark's; one repair commit fixes both.
- The fix loop's limit of attempts is unchanged: a task that stays wrong becomes ⚠️.
- No new stop code, no change of `status_check.py` or of condition 4.

## Acceptance tests

1. In a new repository in a folder outside this one, after a base commit `B`, make empty commits with the subjects
   `p-x F1 / A: ok`, `p F1 / A: wrong name`, `p-x F1 / AA: other task`, and one with the subject `unrelated` and the
   body `p-x F1 / A: only in the body`. The listing of the step 5 bullet over `B..HEAD`, judged by the bullet for task
   A of F1 in plan `p-x`, accepts only the first and rejects the other three. For contrast,
   `git log --invert-grep -P --grep='\A\Qp-x F1 / A: \E' --format=%s B..HEAD` does not list `unrelated`.
2. In the same repository, the repair of the bullet (`git reset --soft B`, one commit) leaves
   `git rev-parse "HEAD^{tree}"` as it was and the listing accepts every line.
3. The header filled in for slug `textkit-slug`, feature F1, task A reads `"textkit-slug F1 / A: <short>"` and
   `"textkit-slug F1 / A: "`, with no `<plan>` left.
4. `git grep -n -e "Commit subject" -e "not the project's name" skills/wave-run` prints the step 5 bullet, the header
   line and the `task-mode.md` sub-item.
5. `python skills/wave-plan/scripts/test_status_check.py` → OK; `git diff --check main` → no output.

Checked while planning (2026-11-28, git 2.52.0.windows.1): on the rehearsal repository
`git log --no-merges --format="%h %s" 47ba683..e9a26d1` prints `e9a26d1 textkit F1 / A: add slugify helper`; on a
scratch repository the `--invert-grep` form of test 1 did not list the commit whose prefix was only in its body.
