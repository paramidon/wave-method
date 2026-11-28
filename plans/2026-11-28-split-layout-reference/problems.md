# Open problems
Next ID: I12

- **[I1 · wave 1 / task B / feature F1] The layout test does not notice that "Trust" or "Stop `git-read-only`" left the
  section table** — where: `skills/wave-plan/layout.md` (the `layout-codex.md` row of "Files of this reference"),
  `skills/wave-plan/scripts/test_layout.py`; expected: acceptance test 3 says a section removed from the table fails the
  test / got: for these two names the test stays OK, because they are bold names, not headings, and nothing refers to
  them as `layout.md`, "<name>"; proposal: accept it as a limit of the test, or add a check for bold section names, or
  make the two sections headings; status: open
- **[I2 · wave 1 / task B / feature F1] The release workflow has not run with the new test** — where:
  `.github/workflows/release.yml`; expected: the test passes where it runs / got: the workflow runs only on a version
  tag and was not run; the test ran with Python 3.14.6 on Windows and Python 3.12.3 in WSL, not with 3.12 on Windows;
  proposal: accept; the next release shows it; status: open
- **[I3 · wave 1 / task D / feature F1] Codex reads each reference file alone but prints several in one call, so the
  output is still cut** — where: `skills/wave-plan/layout.md` "Files of this reference", the reading rule; expected:
  each file received whole, cut lines read before going on / got: the root and all three wave threads printed five or
  six files from one script; one resume thread never received `layout-plans.md` and lines 84-87 of `layout-agents.md`
  and went on to write the plan and the claim (rehearsal S2, E1 not met); proposal: require one file per tool call, not
  only per shell command; status: open
- **[I4 · wave 1 / task D / feature F1] A low output limit still cuts a long `SKILL.md`** — where:
  `skills/wave-run/SKILL.md`; expected: the file read whole / got: a task fix thread read it with a directory listing in
  one command, limit 6000 tokens, and did not read the cut lines (rehearsal S3, E2 not met); proposal: split
  `wave-run/SKILL.md` in a task of its own, or accept as the limit the solution names; status: open
- **[I5 · wave 1 / task D / feature F1] A task session did not read the Codex git-write rules** — where:
  `skills/wave-plan/layout.md` "Who reads what", row "task-mode session"; expected: it reads `layout-codex.md` in Codex
  / got: it never opened it and then made escalated git writes (rehearsal S4); proposal: name the files a task session
  needs at the top of `wave-run/task-mode.md`; status: open
- **[I6 · wave 1 / task D / feature F1] The status step did not read the integration-branch file** — where:
  `skills/wave-plan/layout.md` "Who reads what", row `wave-status`; expected: with a plan in autonomous flow it reads
  `layout-integration.md` / got: it read the reference before any plan file, saw the autonomous plan afterwards and did
  not go back (rehearsal S5); proposal: move the file to "Always" for `wave-status`, or tell `wave-status` to return to
  it after the plan header; status: open
- **[I7 · wave 1 / task D / feature F1] The navigator reads reference files its role does not list** — where:
  `skills/wave-plan/layout.md` "Who reads what"; expected: only `wave-auto/navigator.md` and git state / got: it also
  read `layout.md` and `layout-coordinated.md` (rehearsal S6); no harm seen; proposal: accept, or say in
  `navigator.md` that its references to `layout.md` need not be opened; status: open
- **[I8 · wave 1 / task D / feature F1] The rehearsal ended before the merge, so the merge path was not exercised** —
  where: `docs/rehearsals/codex-split-layout.md`; expected: F1 of the fixture merged into its integration branch (E3) /
  got: `steps 6` was used up after two fixes of the fixture's task; no merge and no review brief (rehearsal S1);
  proposal: run once more with a larger limit, for example `steps 10`, or accept; status: open
- **[I9 · wave 1 / task D / feature F1] A Codex task session formed the report lines of its commit wrongly** — where:
  `skills/wave-run/task-mode.md` "Task session"; expected: four lines as one paragraph before the trailer block / got:
  all four on one line in one commit and literal backslash-n sequences in another, which cost one fix round (rehearsal
  S7); proposal: give a PowerShell commit example in `task-mode.md`; not part of the split; status: open
- **[I10 · wave 1 / task D / feature F1] The `wave-auto` coordinator writes sentences of its own** — where:
  `skills/wave-auto/SKILL.md`; expected: only the lines the skill names, one per step / got: a sentence before
  `Started:` and two sentences in one progress line (rehearsal S8); proposal: not part of the split; accept here or plan
  separately; status: open
- **[I11 · wave 1 / task D / feature F1] The reading behaviour was seen in one run only** — where:
  `docs/rehearsals/codex-split-layout.md` "Not verified"; expected: sessions receive their files / got: one run; which
  files a thread prints together differs between threads; planning, triage, the Codex desktop app, macOS and Linux were
  not tried; proposal: accept; status: open
