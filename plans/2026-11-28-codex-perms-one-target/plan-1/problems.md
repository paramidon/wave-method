# Open problems
Next ID: I20

- **[I17 · wave 4 / task I / feature F1] K9: a Codex task commit subject names the project, not the plan, and the wave merged it**
  — where: `skills/wave-run/SKILL.md:252`, `skills/wave-plan/layout.md:649`; record
  `docs/rehearsals/codex-escalated-writes.md`, "Re-run after the fixes (2026-11-28)", "Findings";
  expected: `textkit-slug F1 / A: …`; got: `textkit F1 / A: add slugify helper` (commit `e9a26d1` of the rehearsal
  repository), accepted by the wave step; unknown whether the wave step or the task shortened the name (the prompt is
  encrypted in the rollout). Auto-approval condition 4 picks commits by this subject, so it does not look at such a
  commit (step 5 still reads the trailer of every commit);
  proposal: put the README slug into the launch header and check the subject prefix in step 5;
  status: open

- **[I18 · wave 4 / task I / feature F1] Not exercised in Codex: the fix loop that removes a byte order mark; not rehearsed: desktop app, a user approving, a rejected escalation**
  — where: `docs/rehearsals/codex-escalated-writes.md`, "Re-run after the fixes (2026-11-28)", "Not verified";
  expected: a mark written by a task is removed before the merge; got: the R1b task wrote none, so that repair never
  ran. The other three were already accepted as limits (I12, I13);
  proposal: accept as a limit;
  status: open

- **[I19 · wave 4 / task I / feature F1] README "Limitations" says the end of a wave in Codex is not verified, then that Codex ran a wave up to the merge**
  — where: `README.md:482-487`; text from `solutions/P3-codex-stop-verbatim.md`, T1;
  expected: the sentences agree; got: "the end of a wave in Codex (task commits, the merge into `integration/<topic>`,
  auto-approval) is not verified yet", true only of the run with the permission profile, stands right before the new
  sentence (found by the coordinator reading the diff);
  proposal: limit the first clause to the run with the profile;
  status: open
