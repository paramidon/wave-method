# Open problems
Next ID: I3

- **[I1 · wave 1 / task B / feature F1] Acceptance test 3 of the P1 solution finds nothing although the behaviour is there: the phrase it greps is split across two lines** — where: `skills/wave-auto/SKILL.md:73-74` (test: `solutions/P1-codex-escalated-writes.md:398`);
  expected: `git grep -n "before any step" skills/wave-auto/SKILL.md` shows the stop only for git writes `none`; got:
  no output, exit 1, because "before any" ends line 73 and "step" starts line 74 (the wrapping comes from the
  solution's own text); proposal: rewrap the sentence so the phrase stays on one line; status: → task E (wave 2)

- **[I2 · wave 1 / task B / feature F1] The "Wave" section of `wave-auto` can lose a `git-read-only` returned by a task, against the new rule that this stop ends the whole run** — where: `skills/wave-auto/SKILL.md:221-228` against `:235-238`;
  expected: `git-read-only` from any task step halts every unit and ends the run, as "Results of steps" says; got: item 3
  of "Wave" halts only the unit, with the first stop or halt among the tasks, and the next paragraph says a halt never
  ends the run, so with parallel tasks another stop (for example `tier-mismatch`) can hide `git-read-only`; proposal:
  say in item 3 that a `git-read-only` of any task ends the run by "Results of steps"; status: → task E (wave 2)
