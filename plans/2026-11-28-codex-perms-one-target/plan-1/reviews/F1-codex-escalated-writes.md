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
