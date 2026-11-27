# F1 · Codex with approvals writes git again

- Branch: `feat/codex-perms-one-target-p1/F1-codex-escalated-writes` · worktree: `D:\Documents\orbits\wave-method.worktrees\codex-perms-one-target-p1-F1`

## How to test

- A: take the profile TOML of "Permissions in Codex", put Windows paths in place of `<parent>` and `<repository>` and
  parse it with Python's `tomllib` → it parses.

## Tasks

- A (wave 1) — The shared rules of the skills now say that in Codex with approvals a git write refused by the sandbox is
  run again with escalated permissions, and a run stops only when that is refused or cannot be asked; the stop prints
  ready settings blocks. Windows paths in the example permission profile are now valid TOML.
