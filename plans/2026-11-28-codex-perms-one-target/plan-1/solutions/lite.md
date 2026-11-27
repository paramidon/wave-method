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
