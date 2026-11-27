# Open problems
Next ID: I17

- **[I3 · wave 2 / task C / feature F1] K1: in Codex the `git-read-only` stop line has not its form**
  — where: `skills/wave-plan/layout.md:251-256`, `skills/wave-auto/SKILL.md:317-324`;
  expected: `Stop git-read-only: <repository>/.git — next: add the permissions below and open a new Codex chat, then
  <command>`; got: no colon, no refused path, no `next:`, sentences of its own; proposal: put the verbatim Codex stop
  line into `wave-auto` itself; once R2 passes, update the README "Limitations" sentence, which says the default
  permissions are not rehearsed to the end although R1 passed through the merge;
  status: open

- **[I4 · wave 2 / task C / feature F1] K2: the permission block is reworded instead of printed as written**
  — where: `skills/wave-plan/layout.md:258-284`, `skills/wave-auto/SKILL.md:321-322`;
  expected: the block text with the `<…>` filled in; got: the first line is gone, the steps are rewritten, the warning
  about a second `[projects.…]` entry is lost, step 3 does not name the command (the TOML blocks are right);
  proposal: require "copy verbatim, change only `<…>`" at the template and in `wave-auto`;
  status: open

- **[I5 · wave 2 / task C / feature F1] K3: the final report of a run that stops before any step is not the template**
  — where: `skills/wave-auto/SKILL.md:275-298`, `317-319`;
  expected: the "End of the run" report without the status step; got: the title and a `Run:` line only, no `stop`
  before the code, no full capabilities line, no Steps, Halts or Next sections; proposal: add a filled example of
  that report to `wave-auto`;
  status: open

- **[I6 · wave 2 / task C / feature F1] K4: the coordinator adds sentences of its own and a second `Started:` line**
  — where: `skills/wave-auto/SKILL.md:52-59`;
  expected: the first message starts with `Started:`, nothing of its own, one `Started:`; got: both in R1 and R2
  (`gpt-6.2-sol`); proposal: the text already forbids it — strengthen it or accept;
  status: open

- **[I7 · wave 2 / task C / feature F1] K5: a task commit subject and new files start with a byte order mark, and the wave merged them**
  — where: `skills/wave-run/SKILL.md:251-252`, `skills/wave-plan/layout.md:647`;
  expected: a subject starting `<plan> <F> / <task>:`; got: it starts with U+FEFF (Windows PowerShell 5.1,
  `Set-Content -Encoding utf8`, `git commit --file`), as do both new `.py` files; a check matching the subject from
  its first character would miss the commit; proposal: require UTF-8 without BOM for messages and files in the task
  header;
  status: open

- **[I8 · wave 2 / task C / feature F1] K6: `wave-status` lists an already removed feature worktree as a leftover**
  — where: `skills/wave-status/SKILL.md:129-130`;
  expected: only existing leftovers; got: a `git worktree remove` line for a folder removed a minute earlier, its
  path taken from the header of the review brief; proposal: take leftovers from `git worktree list` only;
  status: open

- **[I9 · wave 2 / task C / feature F1] K7: a Codex task subagent escalates without trying the plain command first**
  — where: `skills/wave-plan/layout.md:191-203`;
  expected: try, then escalate after a refusal; got: all 7 escalations of the task subagent, two `git status` reads
  among them, with no refusal before; with a user as reviewer these are needless questions; proposal: decide whether
  to allow it, or sharpen the fixed prompt line;
  status: open

- **[I10 · wave 2 / task C / feature F1] K8: 12 of 27 escalation justifications do not name the plan**
  — where: `skills/wave-plan/layout.md:198`;
  expected: a one-line justification naming the plan and what is written; got: for example `May I create the plan
  tracking worktree?`; proposal: put the requirement into the fixed prompt line, or drop it;
  status: open

- **[I11 · wave 2 / task C / feature F1] The rehearsal procedure leaves the R2 clone without the `.agents/` skill links**
  — where: `solutions/P1-codex-escalated-writes.md`, "Rehearsal (task C)", "Fixture";
  expected: a clone of the seed commit is enough to test the skills of the working folder; got: no `.agents/`; the
  run installed them with `install.ps1 -Force` (record, "Setup"); proposal: add that install to the procedure, or
  accept;
  status: open

- **[I12 · wave 2 / task C / feature F1] Not rehearsed: the Codex desktop app, and a user (not the automatic reviewer) approving**
  — where: `docs/rehearsals/codex-escalated-writes.md`, "Not verified";
  expected / got: not run; proposal: accept as a limit (the plan assumes it), or rehearse by hand;
  status: open

- **[I13 · wave 2 / task C / feature F1] Not rehearsed: a rejected escalation and the stop after it, also from one task of a parallel wave**
  — where: `docs/rehearsals/codex-escalated-writes.md`, "Not verified"; `skills/wave-auto/SKILL.md`, "Wave", items 2-3 (task E);
  expected / got: no rejection occurred, so its wording is unknown and the new end-the-run rule never ran; proposal:
  accept as a limit, or force a rejection in a rehearsal;
  status: open

- **[I14 · wave 2 / task C / feature F1] Not verified: that each Codex step and task prompt held the `Git writes:` line**
  — where: `docs/rehearsals/codex-escalated-writes.md`, "Not verified";
  expected / got: `spawn_agent` prompts are encrypted in the rollout files; the subagents did escalate refused writes;
  proposal: accept as a limit;
  status: open

- **[I15 · wave 2 / task C / feature F1] Not rehearsed on escalated writes: triage, planning, several tasks, parallel subagents, medium and high tasks**
  — where: `docs/rehearsals/codex-escalated-writes.md`, "Not verified";
  expected / got: R1 ran one low task from a hand-written plan; proposal: accept as a limit, or rehearse a list start;
  status: open

- **[I16 · wave 2 / task C / feature F1] Not rehearsed: applying the permission block that the stop prints**
  — where: `docs/rehearsals/codex-escalated-writes.md`, "Not verified";
  expected: a new Codex session with the printed profile and trust entry writes git; got: not run (its TOML blocks
  parse); proposal: one more run with them applied, or accept;
  status: open
