# F1 · Codex with approvals writes git again

- Branch: `feat/codex-perms-one-target-p1/F1-codex-escalated-writes` · worktree: `D:\Documents\orbits\wave-method.worktrees\codex-perms-one-target-p1-F1`
- 👀 review since 2026-11-28 03:51

## Essence

In Codex with approvals and no permission profile, `wave-auto` stopped `git-read-only` before trying; now a git write
the sandbox refuses is run again with escalated permissions. Where Codex may not ask, the stop prints a fixed line and
ready permission blocks with your paths.

## How to test

1. In a git repository with this branch's skills and no permission profile, in Codex with default permissions and
   automatic approval review: `$wave-auto <a small list>` (the project's skill) → `Capabilities:` ends
   `git writes escalated`, no stop, and the branch `triage/<topic>` appears.
2. `codex exec -s workspace-write -c 'approval_policy="never"' '$wave-auto <list>'` there → the line
   `Stop git-read-only: <repository>\.git — next: …`, the permission block with your paths, and a report whose
   `### Steps` is `none`.
3. Create a worktree, delete its folder by hand and run `wave-status` → "Leftovers" lists it with
   `git worktree prune`.

## Worth a look

- Accepted by you, not fixed: a Codex task commit may name the project instead of the plan, and auto-approval then
  does not check that commit's model (I17); README "Limitations" has two sentences that disagree about the end of a
  wave in Codex (I19).
- Not exercised in Codex: the repair of a byte order mark, the desktop app, a person approving commands, a rejected
  escalation (I18); earlier accepted limits are in `waves/w02.md`, "Closed problems".
- The permission block is now printed in English, also to a user who writes in another language.
- The Codex plugin you have installed gets the fix only with the next release.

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
- I (wave 4) — The Codex rehearsal was run again and recorded: with default permissions a wave reached the merge,
  and under approval policy `never` the stop printed its template. README and changelog say so.
