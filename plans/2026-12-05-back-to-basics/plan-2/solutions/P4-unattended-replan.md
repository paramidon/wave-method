# P4. An unattended re-plan of one feature, with limits checked by code

User problem: `/wave-plan <plan folder> replan F<k> unattended` plans fixes only for the open problems of that feature;
it never asks (an assumed reading or a stop), changes no other feature, adds no dependency, package, system tool or
test engine, adds at most 3 tasks (a setting); a re-plan that breaks a limit stops and the script parks the feature;
the limits are checked by code after the re-plan · feature F1

## Cause

A re-plan (`skills/wave-plan/SKILL.md` "Re-planning", `:56–72`) takes every open entry of the plan, asks the user when
a problem reads two ways (step 1, `:79–80`), may change any part of the plan and merges the tracking branch into the
main branch (step 9.3, `:227–230`). Nothing bounds its size and no code checks it: a night re-plan grew plan 2 from 3
features to 21 tasks in 9 waves and installed system libraries.

## Approach

- A new form `replan F<k> unattended [max <N>]` runs the existing re-plan procedure for one feature, inside fixed
  limits written in a new section "Unattended re-plan" of `wave-plan/SKILL.md`. Questions become recorded assumed
  readings (the reading with the fewest tasks and files); a limit it cannot keep is a stop before any commit.
- Fixes go only into new waves after the last one. The feature's own unfinished tasks are moved behind the fixes
  ("Moving unfinished tasks"), so they never start from the feature's red branch, and existing wave files stay
  byte-identical. The same operation serves the re-plan by day of a parked feature (P3).
- `status_check.py --replan F<k> --base <commit> [--max-tasks <N>]` compares the plan folder on disk with the plan
  folder at `<commit>` and prints every broken limit. The skill runs it before its commit (with `--base HEAD`, nothing
  committed yet) and undoes its writes on any line; the night script runs it again after the commit (with the
  tracking branch head it noted before the call) and parks the feature when it fails or when there is no new commit.
- Dependencies are not checked in the plan (index, Q3): the night permissions deny package managers, and the script
  checks after each wave that a feature branch changes no dependency or CI file (part 3). The skill text still forbids
  such tasks.

Why moved tasks do not count toward the limit: they are the feature's planned work, rescheduled, not growth; the limit
is on new work. The check counts new task rows of F<k> minus the F<k> tasks that this re-plan turned from ⬜ or ⏸
into ➖. Why git inside the check: the caller needs only the commit; materialising the base folder would be one more
step for the model at night.

## Code D: `status_check.py --replan`

Task D changes only `skills/wave-plan/scripts/status_check.py` and `skills/wave-plan/scripts/test_status_check.py`.
Task A (wave 1) already parses `--replan F<k> --base <commit> [--max-tasks <N>]` (default 3) and calls
`replan(folder, feature, base, max_tasks)`, a stub that returns 2. Replace the stub's body; keep every other mode as
task A left it. Reuse `tables(lines, report)`, `mark(cell)`, `problems(lines)` (tuple `(line, opened, items,
planned)`), `task_features(parsed)` and `entry_features(items, task_feature)` of task A. Standard library only,
Python 3.9 compatible.

### D1 · Reading both sides

- Base files: `git -C <folder> ls-tree -r --name-only <base> -- .` lists the plan folder's files at `<base>`, relative
  to the folder with `/` separators. Each file: `git -C <folder> show <base>:./<path>` (bytes). A git command that
  fails, or an empty list, → print `status_check.py: cannot read the plan folder at <base>` to stderr, return 2.
- Current files: every file under the folder (`Path.rglob("*")`, files only), as paths relative to the folder with
  `/` separators.
- Every text: decode UTF-8, then replace `\r\n` with `\n` before any comparison.
- Parse both `README.md` with `tables(text.splitlines(), lambda *args: None)`; a `ValueError` → stderr, return 2.
  `problems.md` missing on a side → no entries.
- `feature` not among the base Features IDs → stderr `status_check.py: <feature> is not in the plan at <base>`,
  return 2.
- `last` = the largest integer "Wave" cell of the base "Waves" rows (cells that are not integers are skipped; none →
  0).
- Entry blocks: a new helper `entry_blocks(lines)` → dict ID → text: the lines from an entry's header line (the
  `ENTRY` pattern) up to the next header line or the end, joined with `\n`, trailing whitespace stripped. An entry
  concerns F<k> when `entry_features(items, task_feature)` of its side contains it (base entries with the base task
  map, new entries with the current one).

### D2 · Rules

Print one line `<rule>: <detail>` per violation, in the order of the table (rows in README order, files sorted by
path, entries in file order). Return 1 when any line was printed, else 0.

| Rule | Violation | Detail |
|---|---|---|
| `replan-other-feature` | a base Features row of another feature removed or changed (any cell) | `feature F1 row removed` · `feature F1 row changed` |
| `replan-other-feature` | a current Features row whose ID is not in the base | `new feature F4` |
| `replan-feature` | the base Features row of F<k> removed | `feature F2 row removed` |
| `replan-other-feature` | a base Tasks row of another feature removed or changed (any cell) | `task C removed` · `task C changed` |
| `replan-feature` | a base Tasks row of F<k> removed, or changed in a cell other than "Status" | `task D removed` · `task D changed in <column>` (the first such column in header order) |
| `replan-other-feature` | a new Tasks row (ID not in the base) whose "Feature" is not F<k> | `new task Z of F1` |
| `replan-feature` | a new Tasks row of F<k> whose "Wave" is not an integer greater than `last` | `new task X is in wave <cell>, which is not after the last wave <last>` |
| `replan-task-count` | `new − moved > max_tasks`, where `new` = new Tasks rows of F<k>, `moved` = base Tasks rows of F<k> whose base mark is ⬜ or ⏸ and whose current mark is ➖ | `F2 adds <new − moved> tasks (<new> new, <moved> moved), limit <max_tasks>` |
| `replan-wave` | a base Waves row removed, changed in a cell other than "Status", or whose "Status" changed to a cell whose mark is not ➖ | `wave 2 row removed` · `wave 2 row changed` · `wave 2 status changed to <cell>` |
| `replan-wave` | a new Waves row whose "Wave" is not an integer greater than `last` | `new wave <cell> is not after the last wave <last>` |
| `replan-wave` | a base file under `waves/` removed or changed | `waves/w02.md removed` · `waves/w02.md changed` |
| `replan-wave` | a new file `waves/w<NN>.md` whose `NN` is not greater than `last` | `new waves/w02.md is not after the last wave <last>` |
| `replan-file` | `solutions/lite.md` of the base removed, or its current text does not start with the base text | `solutions/lite.md removed` · `solutions/lite.md changed before its end` |
| `replan-file` | any other base file except `README.md`, `problems.md` and `history.md` removed or changed | `<path> removed` · `<path> changed` |
| `replan-file` | a new file that is not `waves/w<NN>.md`, not a `.md` file under `solutions/`, not `history.md` and not `problems.md` | `new file <path>` |
| `replan-other-feature` | a base entry of `problems.md` that does not concern F<k> removed or changed | `entry I2 removed` · `entry I2 changed` |
| `replan-other-feature` | a new entry (ID not in the base) that does not concern F<k> | `new entry I7` |

Free: the README outside its three tables (header, "User problems", "How to try", "Assumptions", known failures),
the Status cells of F<k>'s task rows, F<k>'s Features row, `history.md`, the `Next ID` line, and every entry that
concerns F<k>.

### D3 · Tests

Add a class `ReplanTest` to `test_status_check.py`, skipped when `shutil.which("git")` is None. A helper builds a
git repository in a temporary folder: `git -c init.defaultBranch=main init -q`, the base files under
`plans/x/plan-2/`, `git add -A`, `git -c user.name=t -c user.email=t@t -c commit.gpgsign=false commit -qm base`; a
test then edits files of `plans/x/plan-2/` and runs
`status_check.py <that folder> --replan F2 --base HEAD [--max-tasks N]` with `PYTHONUTF8=1`.

Base files. `README.md`:

```
# Replan plan

- Plan: `plans/x/plan-2/` · slug: `replan-test`
- Re-plans: none

## Features

| ID | Slug | Title | Status | Waiting for | Merged |
|---|---|---|---|---|---|
| F1 | `one` | One | 🔄 | wave 2 | |
| F2 | `two` | Two | ⚠️ blocked I1 | I1 | |

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, B | ⚠️ I1 |
| 2 | `waves/w02.md` | C, D | ⬜ |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `a` | F1 | 1 | low | ✅ |
| B | `b` | F2 | 1 | medium | ⚠️ I1 |
| C | `c` | F1 | 2 | low | ⬜ |
| D | `d` | F2 | 2 | low | ⬜ |

## Assumptions

- none
```

`problems.md`: `# Open problems\nNext ID: I3\n\n- **[I1 · wave 1 / task B / feature F2] red** — status: open\n- **[I2 · wave 1 / task A / feature F1] slow** — status: open\n`;
`waves/w01.md` = `# Wave 1\n`; `waves/w02.md` = `# Wave 2\n`; `solutions/P1-x.md` = `# P1\n`;
`solutions/lite.md` = `# Lite solutions\n\n## P2. y\n`.

The good re-plan (applied on top of the base in every test unless the test says otherwise): F2's row becomes
`| F2 | `two` | Two | ⚠️ blocked I1 | wave 3 | |`; B's status `⚠️ I1 → X`; D's status `➖ superseded by Y`; new Waves
rows `| 3 | `waves/w03.md` | X | ⬜ |` and `| 4 | `waves/w04.md` | Y | ⬜ |`; new Tasks rows
`| X | `fix-b` | F2 | 3 | medium | ⬜ |` and `| Y | `d` | F2 | 4 | low | ⬜ |`; one more line under "Assumptions";
I1's status `→ task X (wave 3)`; new files `waves/w03.md`, `waves/w04.md`, `solutions/P3-fix.md`, `history.md`;
`solutions/lite.md` gains `\n## P4. z\n` at its end.

1. Clean: the good re-plan → exit 0, no output. Then commit it and run with `--base HEAD~1` → exit 0, no output.
2. Good + F1's `Waiting for` `wave 3` → exactly `replan-other-feature: feature F1 row changed`.
3. Good + C's status `➖ dropped` → exactly `replan-other-feature: task C changed`.
4. Good + a row `| Z | `z` | F1 | 3 | low | ⬜ |` → exactly `replan-other-feature: new task Z of F1`.
5. Good + I2's status `won't fix: slow is fine` → exactly `replan-other-feature: entry I2 changed`.
6. Good + B's slug `` `b2` `` → exactly `replan-feature: task B changed in Slug`.
7. Good with X in wave `2` → exactly `replan-feature: new task X is in wave 2, which is not after the last wave 2`.
8. Good + rows X2, X3, X4 of F2 in wave 3 → exactly
   `replan-task-count: F2 adds 4 tasks (5 new, 1 moved), limit 3`; the same with `--max-tasks 4` → exit 0.
9. Good + a line appended to `waves/w02.md` → exactly `replan-wave: waves/w02.md changed`.
10. Good + wave 2's status `➖ dropped (tasks → wave 4)` → exit 0; good + wave 2's status `✅` → exactly
    `replan-wave: wave 2 status changed to ✅`; good + wave 2's "Tasks" cell `C` → exactly
    `replan-wave: wave 2 row changed`.
11. Good + a Waves row `| 1a | `waves/w01a.md` | X | ⬜ |` → exactly
    `replan-wave: new wave 1a is not after the last wave 2`.
12. Good + `solutions/P1-x.md` changed → exactly `replan-file: solutions/P1-x.md changed`.
13. Good but `## P2. y` of `solutions/lite.md` renamed `## P2. y2` → exactly
    `replan-file: solutions/lite.md changed before its end`.
14. Good + a new file `reviews/F2-two.md` → exactly `replan-file: new file reviews/F2-two.md`.
15. Exit 2, each: `--replan F9 --base HEAD`; `--replan F2 --base nosuchrev`; `--replan F2` without `--base`.
16. Only the README rewritten with `\r\n` line endings, no other change → exit 0, no output.

## Text C: `skills/wave-plan/SKILL.md` and `skills/wave-plan/templates.md`

Task C changes only these two files. Each item names an anchor in the file as it is on `main` and the exact new
text. Insert every block verbatim; change nothing else.

### C1 · frontmatter `description`

In the `description:` line, right after `or wants open problems from a plan's problem log re-planned.` insert one space
and:

```text
An unattended form ("/wave-plan <plan> replan F<k> unattended") re-plans one feature for a script that runs waves at night, within limits checked by code.
```

### C2 · "Input"

Right after the bullet `- **An existing plan folder** with open entries in its `problems.md` — re-planning (see below).`
insert:

```text
- **An unattended re-plan of one feature**, for a script that runs waves at night:
  `/wave-plan <plan folder> replan F<k> unattended [max <N>]` ·
  `$wave-plan <plan folder> replan F<k> unattended [max <N>]` (see "Unattended re-plan").
```

### C3 · "Re-planning": two new paragraphs

Right after the paragraph that starts `**Re-planning.**` (it ends
`Run the status check (script, `layout.md`, "Statuses") before committing.`) insert, each paragraph with one blank
line before it:

```text
**Moving unfinished tasks.** To move a feature's unfinished tasks: each of its tasks that is ⬜ or ⏸ becomes
`➖ superseded by <new ID>`, and a new task with a new ID, the same slug, complexity and files, and the same prompt
(only its known failures and `After` brought up to date) goes into a new wave after the last one. Keep their order:
one new wave for each old wave that had such tasks, in the old order. A wave whose tasks are all ➖ now becomes
`➖ dropped (tasks → wave <M>)`. Wave files of earlier waves are not edited.

**A parked feature** (`⏸ parked`, `layout.md`, "Parked features") is re-planned like a blocked one: fix tasks for its
entries in new waves after the last one, then its unfinished tasks moved after them. Its row loses ⏸: ⚠️ blocked with
`Waiting for: wave <M>` while one of its entries waits for a fix task, otherwise 🔄 with `Waiting for: wave <M>`.
```

### C4 · new section "Unattended re-plan"

Right after the paragraph that starts `**Red feature branch at a re-plan.**` (it ends
`Never leave `Known failures: none` in a task that starts from a red branch.`) and before the heading `## Steps`,
insert, with one blank line before and after it:

````text
## Unattended re-plan

`/wave-plan <plan folder> replan F<k> unattended [max <N>]` re-plans one feature for a script that runs waves at
night (`layout.md`, "Unattended runs"); `max` is the task limit, 3 when absent. It is the re-plan above, within these
limits:

- **Only F<k>.** Plan fixes only for the entries of `problems.md` with `status: open` that concern F<k> (its own
  entries and entries that name one of its tasks). Never change a Features row, task row, wave file or entry of
  another feature. No such entry → stop `nothing-to-replan`.
- **Never ask.** Where step 1 would ask, choose the reading that needs the fewest tasks and files, and record it in
  README "Assumptions":
  `Assumed (unattended, not asked) · F<k>: <question> → <chosen reading>; not chosen: <other reading>`.
- **Nothing new to install.** No task may add a package, a dependency, a system tool, a test engine or a CI change.
  A fix that needs one → stop `replan-limit`.
- **Appended.** Fix tasks go into new waves after the last one; then F<k>'s unfinished tasks are moved after them
  ("Moving unfinished tasks"). Existing wave files and solution files stay as they are; `solutions/lite.md` only gains
  sections at its end. A wave of this re-plan may hold one task.
- **At most `max` new tasks**, the moved ones not counted. A fix that needs more → stop `replan-limit`.
- **Checked by code before the commit.** With every file written and nothing committed, run the status check and fix
  what it prints; then run, in the tracking worktree,
  `python <wave skills folder>/wave-plan/scripts/status_check.py <plan folder> --replan F<k> --base HEAD --max-tasks <max>`.
  A printed line → undo every write (`git -C <tracking worktree> checkout -- <plan folder>`, then
  `git -C <tracking worktree> clean -fd -- <plan folder>`) and stop `replan-limit` with that line.
- **Only on the tracking branch.** Commit `Plan <slug>: re-plan F<k> (unattended)`; its `Re-plans:` sub-item ends
  with `· unattended F<k>`. Skip step 9.3: never merge into the main branch; never push.

A stop is the first line after `Started:`, `Stop <code>: <one line> — next: <action>`, and writes nothing:
`wave-running` (a wave of the plan is 🔄), `nothing-to-replan`, `replan-limit`. The script reads the result from git:
a new commit on `plan/<slug>` that passes the same check.
````

### C5 · step 6

Replace `- A wave with one task is allowed only for a `high` task that cannot be paired or sliced.` with:

```text
- A wave with one task is allowed only for a `high` task that cannot be paired or sliced, or in an unattended re-plan.
```

### C6 · step 8

1. Replace `- No single-task waves except an unpairable `high` task; no solo `low`/`medium` task anywhere.` with:

   ```text
   - No single-task waves except an unpairable `high` task or a wave of an unattended re-plan; no other solo
     `low`/`medium` task.
   ```

2. In the bullet `- Feature IDs and task IDs are unique in the plan; slugs are distinct; …`, replace
   `slugs are distinct;` with:

   ```text
   slugs are distinct, except that a moved task keeps its slug;
   ```

3. Right after the bullet `- Re-plan: the status check (script, `layout.md`, "Statuses") passes.` insert:

   ```text
   - Unattended re-plan: the `--replan` check prints nothing.
   ```

### C7 · step 9

Right after the sentence `If the main checkout is not ready, do not touch it: give the user the merge command.`
(item 3) insert one space and:

```text
An unattended re-plan skips this item.
```

### C8 · `skills/wave-plan/templates.md`

1. Replace the README template line
   ``- Re-plans: none (later one sub-item each: `<date> at <hash>, <start HH:MM> – <end HH:MM>: <what>`; details in `history.md`)``
   with:

   ```text
   - Re-plans: none (later one sub-item each: `<date> at <hash>, <start HH:MM> – <end HH:MM>: <what>`, ending with `· unattended F<k>` for an unattended re-plan; details in `history.md`)
   ```

2. In the README template's `## Assumptions` section, right after the line `- …`, insert:

   ```text
   - Assumed (unattended, not asked) · F<k>: <question> → <chosen reading>; not chosen: <other reading> (unattended re-plan only: `wave-plan`, "Unattended re-plan")
   ```

## Limits

- The check sees the plan folder only. Whether a task installs something is checked at run time (night permissions
  and the script's dependency-file check of part 3), not here.
- README prose (assumptions, "How to try", known failures) is free: the check cannot tell which feature a sentence
  is about. The tables, wave files, solution files and entries are what other features' work depends on.
- When the re-plan stops, nothing is committed: the script sees no new commit on `plan/<slug>` and parks F<k>; the
  stop line is only in the session's text, for the script's log.

## Acceptance tests

1. `python skills/wave-plan/scripts/test_status_check.py` → every test OK: 21 old, 17 of P2 A6 and 16 of D3 (skipped
   only where git is missing).
2. In a scratch clone, a plan folder re-planned by hand as the good re-plan of D3 passes
   `status_check.py <folder> --replan F2 --base HEAD` with exit 0; adding one task row of another feature makes it exit
   1 with one `replan-other-feature` line (the same as tests 1 and 4 of D3).
3. `skills/wave-plan/SKILL.md` has the heading `## Unattended re-plan` right before `## Steps`, the paragraphs
   starting `**Moving unfinished tasks.**` and `**A parked feature**`, the Input bullet
   `- **An unattended re-plan of one feature**` and the self-check bullet
   `- Unattended re-plan: the `--replan` check prints nothing.`
4. `skills/wave-plan/templates.md` contains `· unattended F<k>` and `Assumed (unattended, not asked)`.
5. `git grep -n -i -E "autonomous|wave-auto|integration/" -- skills ':!skills/wave-plan/CHANGELOG.md'` prints nothing.
