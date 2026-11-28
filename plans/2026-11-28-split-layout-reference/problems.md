# Open problems
Next ID: I12

- **[I3 · wave 1 / task D / feature F1] Codex reads each reference file alone but prints several in one call, so the
  output is still cut** — where: `skills/wave-plan/layout.md` "Files of this reference", the reading rule; expected:
  each file received whole, cut lines read before going on / got: the root and all three wave threads printed five or
  six files from one script; one resume thread never received `layout-plans.md` and lines 84-87 of `layout-agents.md`
  and went on to write the plan and the claim (rehearsal S2, E1 not met); proposal: require one file per tool call, not
  only per shell command; status: → task E (wave 2), checked by task F
- **[I5 · wave 1 / task D / feature F1] A task session did not read the Codex git-write rules** — where:
  `skills/wave-plan/layout.md` "Who reads what", row "task-mode session"; expected: it reads `layout-codex.md` in Codex
  / got: it never opened it and then made escalated git writes (rehearsal S4); proposal: name the files a task session
  needs at the top of `wave-run/task-mode.md`; status: → task E (wave 2), checked by task F
- **[I6 · wave 1 / task D / feature F1] The status step did not read the integration-branch file** — where:
  `skills/wave-plan/layout.md` "Who reads what", row `wave-status`; expected: with a plan in autonomous flow it reads
  `layout-integration.md` / got: it read the reference before any plan file, saw the autonomous plan afterwards and did
  not go back (rehearsal S5); proposal: move the file to "Always" for `wave-status`, or tell `wave-status` to return to
  it after the plan header; status: → task E (wave 2), checked by task F
- **[I8 · wave 1 / task D / feature F1] The rehearsal ended before the merge, so the merge path was not exercised** —
  where: `docs/rehearsals/codex-split-layout.md`; expected: F1 of the fixture merged into its integration branch (E3) /
  got: `steps 6` was used up after two fixes of the fixture's task; no merge and no review brief (rehearsal S1);
  proposal: run once more with a larger limit, for example `steps 10`, or accept; status: → task F (wave 2)
