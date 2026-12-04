# Open problems
Next ID: I2

- **[I1 · wave 1 / task A / feature F1] The restored `wave-run` skill was not exercised in a live wave run** — where:
  `skills/wave-run/SKILL.md`, `skills/wave-run/task-mode.md`, `skills/wave-run/merge.md`; expected: the rolled-back
  skill with its re-applied fixes runs a wave; got: only text checks (diff against `v2.12.0`, markers of the fixes,
  table cells, section references) — the files are prompts without tests, and the waves of this plan run with the
  installed v2.15.0 skills;
  proposal: accept as is, or run one small trial plan with the skills of the feature branch before F1 is merged;
  status: open
