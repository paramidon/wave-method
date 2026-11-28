# Lite solutions (low problems)

## P2. Two wording gaps of `wave-auto` found in wave 1

User problem: the stop rule for git writes `none` is not found by its check (I1), and a task's `git-read-only` can be
lost (I2) · feature F1

**Edit:** three replacements in `skills/wave-auto/SKILL.md`; a block between lines of five tildes is the text, without
the tilde lines. Each block keeps its line breaks: the checks search for phrases that must stay on one line.

**E1 (I1)**, "Capabilities", the `git writes` bullet (`:72-75`). Replace the whole bullet with:

~~~~~
- git writes: `direct`, `escalated` or `none` (`wave-plan/layout.md`, "Vendors", "Git writes in Codex"; in Claude Code
  `direct`), judged from what the environment states, never by a probe write.
  `none` → stop `git-read-only` before any step.
  `escalated` → go on: never stop because `.git` or the folder that holds the repository is not writable without
  approval;
~~~~~

**E2 (I2)**, "Wave", items 2 and 3 of the numbered list (`:220-224`). Replace both items with:

~~~~~
2. Only then: each listed task that cannot run here goes to "Session fallback". Once any task has returned a stop
   that ends the run ("Results of steps"), start no further one.
3. A task of 1 or 2 returned a stop that ends the run (`git-read-only` among them, "Results of steps") → end the run
   with the first such stop, whatever the other tasks returned. Else no task of 1 returned a stop (`tier-mismatch`,
   `capability-missing`, …) and no task of 2 was halted → the `wave` step again (the resume). Otherwise halt the unit
   with the first such stop or halt. Without a resume the commits of the other tasks stay on their branches, and the
   next `/wave-auto <start>` · `$wave-auto <start>` resumes the wave, where they return `already committed`.
~~~~~

**E3 (I2)**, "Wave", the paragraph that starts `A halt never ends the run` (`:228-229`). Replace it with:

~~~~~
A halt of one unit never ends the run and prints no `Stop` line: the unit goes to "Halts", and the loop navigates
again with that unit skipped ("Loop").
~~~~~

**Check:** `git grep -n "before any step" skills/wave-auto/SKILL.md` prints one line, the one with
`` `none` → stop `git-read-only` ``; `git grep -n "A task of 1 or 2 returned a stop that ends the run"
skills/wave-auto/SKILL.md` prints one line, item 3 of "Wave"; `git grep -n "A halt never ends the run"
skills/wave-auto/SKILL.md` prints nothing.

Tried at the re-plan of 2026-11-28 on a throwaway checkout of the feature branch at `535142d`: the three blocks applied,
the checks above held, the 43 checker tests passed and `git diff --check main` was clean.

## P5. `wave-status` lists a worktree that is already gone

User problem: `wave-status` lists an already removed feature worktree as a leftover, its path taken from the review
brief (I8) · feature F1

**Edit:** two edits in `skills/wave-status/SKILL.md`; a block between lines of five tildes is the text, without the
tilde lines.

**V1**, "Report", the `Leftovers:` bullet: right after its sentence `Give a suggested cleanup command for each, as
described below.` add:

~~~~~
  A worktree is a leftover only when `git worktree list --porcelain` lists it, at the path it lists: never take
  a worktree path from a README, a review brief, a wave file or the naming rule of `layout.md`. A listed worktree
  marked `prunable` (its folder is gone) is a leftover with the command `git worktree prune`. A branch is a leftover
  only when `git branch --list` lists it.
~~~~~

Keep the bullet's two-space continuation indent; the sentence after the insertion (`In autonomous flow the kept
branches …`) starts on its own line.

**V2**, "Suggested commands", replace the bullet `- Leftover worktree: `git worktree remove <absolute worktree path>`.`
with:

~~~~~
- Leftover worktree: `git worktree remove <absolute worktree path>`, the path as `git worktree list --porcelain`
  prints it; a `prunable` one: `git worktree prune`.
~~~~~

**Check:** `git grep -n "only when \`git worktree list --porcelain\` lists it" skills/wave-status/SKILL.md` prints one
line in "Report"; `git grep -n "git worktree prune" skills/wave-status/SKILL.md` prints two lines (V1, V2); the
checker tests, `status_check.py` on `examples/*/` and `git diff --check main` stay clean. R1b of task I: the final
status report lists no worktree that `git worktree list` does not list
(`solutions/P3-codex-stop-verbatim.md`, "Rehearsal re-run (task I)").

### Evidence (re-plan 2026-11-28, round 2)

Disputed assumption of I8: the status reader takes leftover worktrees from git. The text names
`git worktree list --porcelain` among what to read (`skills/wave-status/SKILL.md:66`) but not as the source of
leftovers, and in R1 the status step built the path `…/textkit-slug-F1` from the header of `reviews/F1.md` while its own
`git worktree list` at 02:16 no longer showed it (record, K6). Run in a scratch repository (git 2.52.0.windows.1):

- `git worktree add ../wt-x feat/x`, `git worktree add ../wt-y feat/y`, then `git worktree remove ../wt-x` and
  `rm -rf ../wt-y`: `git worktree list --porcelain` no longer lists `wt-x`, lists `wt-y` with the line
  `prunable gitdir file points to non-existent location`, and `git branch --list "feat/*"` still lists both branches.
- After `git worktree prune` the `wt-y` entry is gone.

Conclusion: `git worktree list --porcelain` is the authority for worktrees: a removed one is absent, a deleted folder
shows as `prunable` and needs `git worktree prune`, not `git worktree remove`.
