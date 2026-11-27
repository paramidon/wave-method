# F1 · Codex with approvals writes git again

- Branch: `feat/codex-perms-one-target-p1/F1-codex-escalated-writes` · worktree: `D:\Documents\orbits\wave-method.worktrees\codex-perms-one-target-p1-F1`

## How to test

- A: take the profile TOML of "Permissions in Codex", put Windows paths in place of `<parent>` and `<repository>` and
  parse it with Python's `tomllib` → it parses.
- B: in Codex with `workspace-write` and approvals, without the profile, `$wave-auto <list>` → the `Capabilities:`
  line ends `git writes escalated`, no stop; with `approval_policy="never"` → `Stop git-read-only` before any step,
  followed by the permission block.
- E: `wave-auto` "Capabilities", "git writes" → the `none` stop stands on one line; "Wave", item 3 → a stop that
  ends the run ends it whatever the other tasks returned.
- D: README "Codex permissions" → with approvals nothing has to be configured; "Limitations" links the record.
- F: in Codex where git is read-only (`approval_policy="never"`), `$wave-auto <task>` → the last message matches the
  example of `wave-auto` "Stop `git-read-only`" line by line, with your own paths.
- G: in a repository where a commit subject and a new file start with U+FEFF, run the commands of `wave-run` step 5
  "Byte order mark" → the log prints the commit and `git grep` prints `HEAD:<file>`; after `git reset --soft <base>` and
  a commit with `-m … --trailer "Wave-Model: x"` both print nothing.
- H: create a worktree, delete its folder by hand and run `wave-status` → "Leftovers" lists it with
  `git worktree prune`; a worktree removed with `git worktree remove` does not appear, even if a brief names its path.

## Tasks

- A (wave 1) — The shared rules of the skills now say that in Codex with approvals a git write refused by the sandbox is
  run again with escalated permissions, and a run stops only when that is refused or cannot be asked; the stop prints
  ready settings blocks. Windows paths in the example permission profile are now valid TOML.
- B (wave 1) — `wave-auto` in Codex stops `git-read-only` in advance only when the session can neither write git nor
  ask; otherwise a refused write is run again escalated, and writing subagents get that instruction in their prompt.
- E (wave 2) — The rule "no git writes → stop before any step" stands on one line, and a stop that ends the run now
  ends it even when another task of the wave returned a different stop.
- D (wave 2) — README and the changelog say that Codex with approvals needs no permission profile, and what was
  rehearsed.
- F (wave 3) — In Codex `wave-auto` now carries the `git-read-only` stop line, the permission block and a filled example
  of a run with no step, to be printed word for word; `layout.md` says the block is printed as written, in English.
- G (wave 3) — Task subagents are told how to commit and write files without a byte order mark, and the wave sends a
  task with such a mark back to be fixed.
- H (wave 3) — `wave-status` lists a leftover worktree only when git still lists it, and suggests `git worktree prune`
  when its folder is already gone.
