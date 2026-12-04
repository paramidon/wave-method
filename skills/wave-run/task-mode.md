# wave-run — task mode

Read by the `wave-run` coordinator when `SKILL.md` step 1 says so, and by a task-mode session as its first file after
`SKILL.md`.

One task in one fresh session, whose model is of the task's tier or higher and which has the task's `Needs`.

- Coordinator: in step 4 prepare the task's worktree (task worktree or feature worktree, see `SKILL.md` step 4) but
  do not launch it. When the other tasks of the wave are merged and checked, end the wave file's Execution with
  `Waiting: task mode <IDs> — next: <commands>`, commit `Plan <plan>: wave <N> waiting for task mode` (the wave
  stays 🔄), and report one command per task in launch-group order, in both forms (`layout.md`, "Commands"):
  `/wave-run <plan folder> <N> task <ID>` · `$wave-run <plan folder> <N> task <ID>` —
  "fresh session, model: <models of the task's tier> (<tier>), needs <tool>".
- Task session (`/wave-run <plan folder> <N> task <ID>` · `$wave-run <plan folder> <N> task <ID>`):
  first apply the tier gate (`layout.md`, "Tier gate"): name the exact model this session runs on; below the
  task's tier, or unknown → stop `tier-mismatch` and do nothing else. Then check the wave is 🔄 with
  `Waiting: task mode` naming `<ID>`, and that the session has the task's `Needs`; otherwise stop
  `capability-missing`. Read only
  `README.md`, the wave file and the solution files the prompt names. Do the task from its prompt in the
  prepared worktree, commit there by "Commit rules" below, run the check command, write nothing under `plans/`, and
  report the result in the language of the user's messages in this session and the next command
  `/wave-run <plan folder> <N>` · `$wave-run <plan folder> <N>`.
- Resume (`/wave-run <plan folder> <N>` · `$wave-run <plan folder> <N>` on a wave waiting for task mode):
  check each waiting task as in
  `SKILL.md` step 5 (including its tier gate), merge as in `SKILL.md` step 6, then continue with the remaining steps. A waiting task without commits is
  reported again with its command; the wave keeps waiting.

End your report with exactly this block (one item per line, "none" when empty):
Model: <the exact model ID this session runs on>
Done: <what changed for the user or the project, in one or two plain sentences, not file names>
Try: <the actions specific to this change that show it works → what one should see; not how to build, start or test the project; "none" when nothing is visible>
Changed: <files>
Checked: <command> → <result>
Not checked: <what, and why>
Problems: **[wave <N> / task <ID> / feature <F>] <essence>** — where: <file:line>; expected / got; proposal: <…>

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
