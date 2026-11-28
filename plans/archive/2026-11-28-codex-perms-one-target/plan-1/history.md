# History

## Re-plan of 2026-11-28 (I1, I2)

- Round 1 for F1: a normal re-plan. Both entries are wording gaps of `skills/wave-auto/SKILL.md`, found in wave 1,
  task B. They became P2 (`solutions/lite.md`) and one `low` task E.
- E joins wave 2, which has not run, instead of a wave of its own: a `low` task never gets a solo wave, and the
  rehearsal (C) installs the skills from the feature branch, so it has to see the fixed text. Order in the wave: E, then
  C, then D.
- The wording of S1 in `solutions/P1-codex-escalated-writes.md` for "Capabilities" is replaced by E1 of `lite.md`.
  Acceptance test 3 of P1 is unchanged and holds after E.
- I2 is fixed for every stop that ends a run, not only `git-read-only`: "Results of steps" already lists them.
- The rehearsal does not exercise I2 (a task that returns `git-read-only` beside another stop); it is checked by reading
  the text only.
- Planned by `claude-sonnet-5-5`, below the high tier the planning skill recommends.

## Re-plan of 2026-11-28 (I3, I4, I5, I7, I8)

- Round 2 for F1 (the first re-plan named it under `fixes:`): escalated. Each disputed assumption was tested by running
  code, and the evidence is in the solution files: `solutions/P3-codex-stop-verbatim.md` (two Codex runs of R2 with
  the new `wave-auto` text, codex-cli 0.167.0-alpha.3.2, `gpt-6.2-sol`), `solutions/P4-task-commit-bom.md` (Windows
  PowerShell 5.1 and git in a scratch repository) and `solutions/lite.md`, P5 (git worktree listing).
- The user decided on 2026-11-28 to fix I3, I4, I5, I7 and I8 and accepted I6 and I9-I16 as known limits (closed in
  `waves/w02.md`); nothing is planned for them.
- I3, I4 and I5 are one problem P3: all three are the output of one stop in R2, in the same two files. The first Codex
  probe left `/` after a filled Windows path; the values list of W5 got a bullet for it, and the second probe matched
  the example line for line (one extra blank line after the report title, tolerated by P3 test 6).
- The permission block is now printed in English as written; before, its prose was to be translated. Recorded in the
  README "Assumptions".
- I7 (P4) is fixed twice: the launch header names ways to commit without a mark, and step 5 catches one with git's
  PCRE (`\x{FEFF}`; the byte form finds nothing and `-G` refuses `-P`). The repair squashes the task's commits with
  `git reset --soft`, used only by the task in its fix loop.
- I8 (P5) is low: `wave-status` takes leftover worktrees from `git worktree list --porcelain` only.
- Every new task is `high` (escalated re-plan, round 2). F, G and H share wave 3 (disjoint files, task worktrees); I is
  a single-task wave 4 because the re-run needs all three fixes. I re-runs R1 too: it is the only end-to-end check of
  P4's header line in a Codex task subagent and of P5 in a status step, and the README "Limitations" sentence needs both
  runs to pass.
- The entries point at the task that edits the text (F, G, H); task I verifies them in wave 4. A finding of I is a new
  entry, and F1 would then be at round 3: held, unless the user gives `override F1: <direction>`.
- Probe leftovers: `~/wave-rehearsal-20261128-0207/probe-p3` (fixture) and `calls/P3-R2*` in the same scratch folder;
  nothing else outside the plan folder was written, and the throwaway worktree was removed.
