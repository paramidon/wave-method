# F1 · A task commit subject that does not name the plan is not merged

- Branch: `feat/task-subject-slug/F1-task-commit-prefix` · worktree: `D:\Documents\orbits\wave-method.worktrees\task-subject-slug-F1`
- 👀 review since 2026-11-28 15:59

## Essence

Before, a task could name its commit after the project instead of the plan, the wave step merged it, and auto-approval
never checked that commit's model. Now such a commit is sent back to be renamed before it is merged.

## How to test

1. Run `git grep -n -e "Commit subject" -e "not the project's name" skills/wave-run` on the feature branch → three
   places: the launch header, the new check in step 5 and the task-mode rule.

## Worth a look

No agent has run the new rule in a wave yet: only its git commands were tried. The installed copies of the skills under
`.claude/skills/` and `.agents/skills/` are not changed by this feature. One new sentence of step 4 ("Fill in every
`<…>` of the header") is broader than it means; accepted as is.

## Tasks

- A (wave 1) — a task whose commit subject does not start with the plan slug, feature and task goes back to the fix loop
  before it is merged; the launch header and task mode say that `<plan>` is the plan's slug, not the project's name.

## Check

`python skills/wave-plan/scripts/test_status_check.py && git diff --check main` → 43 tests OK, no output;
`status_check.py` on `examples/*/` → no output; tests added or changed: none
