# F1 · A task-mode session gets the commit rules even when its reads are cut

- Branch: `feat/task-mode-commit-rules/F1-task-mode-commit-rules` · worktree: `D:\Documents\orbits\wave-method.worktrees\task-mode-commit-rules-F1`
- 👀 review since 2026-11-28 16:44

## Essence

Before, a session running one task found its commit rules only in the middle of a long skill file, and a cut read in
Codex could hide them. Now the rules are written out in the short task-mode file, and the top of the skill sends the
session there first.

## How to test

1. Open `skills/wave-run/task-mode.md` on the feature branch, section "Commit rules" -> staging by name, the subject
   form, the trailer block, UTF-8 without a byte order mark, English and the Codex `git-read-only` stop are all there.
2. Read `skills/wave-run/SKILL.md` right before "Layout" -> a task-mode session is told to read `task-mode.md` next,
   whole and on its own.

## Worth a look

No live Codex session has read the new rules (I1, accepted). The paragraph before "Layout" says to read `task-mode.md`
before any other file, while "Layout" still says to read `layout.md` first. The installed copies of the skills under
`.claude/skills/` and `.agents/skills/` are not changed by this feature.

## Tasks

- A (wave 1) — the commit rules are written out in `task-mode.md`, section "Commit rules".
- B (wave 1) — the top of `SKILL.md` now sends a task-mode session to `task-mode.md` first.

## Check

`python skills/wave-plan/scripts/test_status_check.py && git diff --check main` → 43 tests OK, diff check clean;
`status_check.py` on `examples/*/` silent; tests added or changed: none
