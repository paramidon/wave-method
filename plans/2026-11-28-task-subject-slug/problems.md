# Open problems
Next ID: I5

- **[I1 · wave 1 / task A / feature F1] No agent has run the new commit subject rule in a wave** — where:
  `skills/wave-run/SKILL.md` step 5 "Commit subject", `skills/wave-run/task-mode.md` "Commit subject"; expected: a
  wrongly named task commit is sent back, and a task-mode session rewords its own / got: only the git commands were tried
  on a scratch repository (acceptance tests 1 and 2); the installed copies under `.claude/skills/` and `.agents/skills/`
  were left alone, as the task asked; proposal: accept — README "Assumptions" leaves this to the next Codex rehearsal;
  status: open
- **[I2 · wave 1 / task A / feature F1] The new step 4 sentence is worded and placed imprecisely** — where:
  `skills/wave-run/SKILL.md:238-239`; expected: only the coordinator's placeholders are filled in before launch, and the
  sentence that ends with a colon leads into the header block / got: "Fill in every `<…>` of the header" also covers
  placeholders the task fills itself (`<short>`, `<model ID>`, the report block), and the sentence now stands between
  that colon and the block; the text is verbatim from `solutions/P1-task-commit-subject.md`; proposal: say that the
  header's placeholders are filled in except those the task writes itself, and move the sentence before "Launch each
  task as a subagent"; status: open
- **[I3 · wave 1 / task B / feature F2] The rewritten Limitations bullet was not viewed as rendered Markdown** — where:
  `README.md:482-490`; expected: it renders as one list item / got: not viewed; the diff shows an ordinary list item with
  indented continuation lines, like its neighbours; proposal: accept, or look at it on the feature branch; status: open
- **[I4 · wave 1 / task B / feature F2] The task doubts that the rehearsal records support "the rails are not enforced
  limits"** — where: `README.md:488-489`; expected: every sentence of the new text is supported by the records / got: a
  record shows a rail ending a Codex run (`docs/rehearsals/coordinator-codex-cli.md`, X3, `ended by rail: steps 4`).
  Coordinator's reading: no contradiction — the sentence says the rails are rules the agent follows, not a mechanism
  that forces a stop, and `main` already said the same; proposal: accept, no change; status: open
