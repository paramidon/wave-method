# Open problems
Next ID: I19

- **[I3 · wave 1 / task D / feature F1] Codex reads each reference file alone but prints several in one call, so the
  output is still cut** — where: `skills/wave-plan/layout.md` "Files of this reference", the reading rule; expected:
  each file received whole, cut lines read before going on / got: the root and all three wave threads printed five or
  six files from one script; one resume thread never received `layout-plans.md` and lines 84-87 of `layout-agents.md`
  and went on to write the plan and the claim (rehearsal S2, E1 not met). Task E did not fix it; seen again in run 2
  (task F, finding T1): the resumed wave step read five `layout-*.md` files by one script, stored them and printed four
  in one call; the cut lines (the last rows of the "Decision table" and most of "Integration target") were never read,
  and it merged the fixture's feature after that. It also read other skill files together in one script; proposal: say
  that one tool call runs one read command and that stored texts are not printed several at once, or accept as a limit;
  status: open
- **[I12 · wave 2 / task E / feature F1] One reading sentence of `wave-run/SKILL.md` has other words than the solution
  gives** — where: `skills/wave-run/SKILL.md:14-15`; expected: the short form "whole and in a tool call …" / got: the
  full phrase "in a tool call of its own that prints that file and nothing else", which acceptance test 2 needs to count
  two matches in the file; proposal: accept the full phrase; status: open
- **[I13 · wave 2 / task E / feature F1] Re-wrapped lines are wider than the files' usual width** — where:
  `skills/wave-plan/layout.md:21-25`; expected: about 120 columns / got: up to 125 columns; proposal: accept, or
  re-wrap with the next edit of the file; status: open
- **[I14 · wave 2 / task F / feature F1] The first read of a step thread is still combined with another command and
  cut** — where: `skills/wave-status/SKILL.md:39-41`, `skills/wave-auto/SKILL.md:97-109`; expected: the file whole,
  alone / got: the status thread read `wave-status/SKILL.md` with a directory listing and did not read the cut lines
  104-147 and 154-163; its report's `Integration:` line lacks the review and merge clause. Before that call it had no
  skill file, so the rule stood only in the file it was reading (rehearsal run 2, T2); proposal: put the reading rule
  into the step prompt template; status: open
- **[I15 · wave 2 / task F / feature F1] A skill file is read in one tool call with another command** — where:
  `skills/wave-plan/layout.md:21-23`, `skills/wave-auto/navigator.md`; expected: the file in a call of its own / got:
  the root session, which had the rule, read `layout.md` in one script with `Get-Date`; the second navigator read it
  with three git commands; nothing was cut (T3); proposal: add the rule to `navigator.md` or to the step prompt
  template; status: open
- **[I16 · wave 2 / task F / feature F1] A skill file is read as a slice** — where: `skills/wave-plan/layout.md:21-22`;
  expected: never by a search or a line range / got: the resumed wave step printed only a slice of the stored
  `wave-plan/templates.md`; the review brief it wrote has its `## Check` section (T4); proposal: name slices of stored
  text in the rule, or accept; status: open
- **[I17 · wave 2 / task F / feature F1] The `wave-auto` coordinator still writes a sentence before `Started:`** —
  where: `skills/wave-auto/SKILL.md:57-58`; expected: the first message starts with `Started:` / got: one sentence
  before it, as in run 1 (T5; I10 was accepted for run 1); proposal: accept as known model behaviour; status: open
- **[I18 · wave 2 / task F / feature F1] What run 2 did not cover** — where: `docs/rehearsals/codex-split-layout.md`,
  run 2 "Not verified"; expected: the reading and the merge path seen in use / got: one run; no fix round and no run of
  more than six steps (it used 3 of 10); the step prompts are encrypted; not seen whether a line was received before the
  step that needed it; planning and triage in Codex, the desktop app, a user as reviewer, `medium` and `high` tasks,
  parallel subagents, macOS and Linux not tried; proposal: accept; status: open
