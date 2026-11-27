# Open problems
Next ID: I17

- **[I3 · wave 2 / task C / feature F1] K1: in Codex the `git-read-only` stop line has not its form**
  — where: `skills/wave-plan/layout.md:251-256`, `skills/wave-auto/SKILL.md:317-324`;
  expected: `Stop git-read-only: <repository>/.git — next: add the permissions below and open a new Codex chat, then
  <command>`; got: no colon, no refused path, no `next:`, sentences of its own; proposal: put the verbatim Codex stop
  line into `wave-auto` itself; once R2 passes, update the README "Limitations" sentence, which says the default
  permissions are not rehearsed to the end although R1 passed through the merge;
  status: → task F (wave 3)

- **[I4 · wave 2 / task C / feature F1] K2: the permission block is reworded instead of printed as written**
  — where: `skills/wave-plan/layout.md:258-284`, `skills/wave-auto/SKILL.md:321-322`;
  expected: the block text with the `<…>` filled in; got: the first line is gone, the steps are rewritten, the warning
  about a second `[projects.…]` entry is lost, step 3 does not name the command (the TOML blocks are right);
  proposal: require "copy verbatim, change only `<…>`" at the template and in `wave-auto`;
  status: → task F (wave 3)

- **[I5 · wave 2 / task C / feature F1] K3: the final report of a run that stops before any step is not the template**
  — where: `skills/wave-auto/SKILL.md:275-298`, `317-319`;
  expected: the "End of the run" report without the status step; got: the title and a `Run:` line only, no `stop`
  before the code, no full capabilities line, no Steps, Halts or Next sections; proposal: add a filled example of
  that report to `wave-auto`;
  status: → task F (wave 3)

- **[I7 · wave 2 / task C / feature F1] K5: a task commit subject and new files start with a byte order mark, and the wave merged them**
  — where: `skills/wave-run/SKILL.md:251-252`, `skills/wave-plan/layout.md:647`;
  expected: a subject starting `<plan> <F> / <task>:`; got: it starts with U+FEFF (Windows PowerShell 5.1,
  `Set-Content -Encoding utf8`, `git commit --file`), as do both new `.py` files; a check matching the subject from
  its first character would miss the commit; proposal: require UTF-8 without BOM for messages and files in the task
  header;
  status: → task G (wave 3)

- **[I8 · wave 2 / task C / feature F1] K6: `wave-status` lists an already removed feature worktree as a leftover**
  — where: `skills/wave-status/SKILL.md:129-130`;
  expected: only existing leftovers; got: a `git worktree remove` line for a folder removed a minute earlier, its
  path taken from the header of the review brief; proposal: take leftovers from `git worktree list` only;
  status: → task H (wave 3)
