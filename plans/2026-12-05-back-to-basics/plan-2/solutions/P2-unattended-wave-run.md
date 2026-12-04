# P2. An unattended form of `wave-run` that never asks: a fixed answer or a stop

User problem: `wave-run` gets a form `/wave-run <plan folder> <N> unattended [park <F-IDs>]` for the night script that
never asks; every question gets a fixed answer or becomes a stop; it never merges into `main` and never pushes; the
script reads the outcome from git through `status_check.py` · feature F1

## Cause

`skills/wave-run/SKILL.md` asks the user at three points: leftover task branches (step 1, `:149–151`), open entries
(step 1, `:152–153`) and each ready feature (step 10, `:371–383`); it also asks after an out-of-scope edit (step 5,
`:275–279`) and leaves `red-before-wave`, `design-conflict` and `red-after-merge` to the user (Stops, `:107–109`).
Its outcome exists only in the session's text: a stop before the wave started writes nothing (`:92–94`), and
`skills/wave-plan/scripts/status_check.py` only checks consistency (`check()` `:75`, `main()` `:135`, one argument).
A script cannot run a wave without someone to answer, and cannot tell from git how the wave ended.

## Approach

- One new section "Unattended form" in `wave-run/SKILL.md` with a table: each point where the skill asks or leaves a
  decision to the user, and its unattended answer. The three answers the user named are taken as given
  (`open-problems` and `leftover-branches` stop; a ready feature waits for review without a question). The points
  that only stop one feature (a red check before the wave, an out-of-scope edit, a conflict that would change a
  solution, a task still red after its fix loop) become feature-level answers — an entry, the task ⚠️, its dependants
  skipped, the wave goes on — so that one failing feature does not end the night for the whole plan ("Decisions
  already made": only that feature is parked, the others keep running). They are the answers of the removed
  `wave-run/autonomous.md` without its merges. Every other stop stays a stop.
- Every stop of the unattended form is written to the wave file's Execution and committed, also one before the wave
  started (except `wave-running`: another run holds the lock), so git always holds the outcome.
- `status_check.py` gains two read-only modes for the script: `--outcome` prints the plan's state as tab-separated
  lines with ASCII status words (bash reads them with `IFS=$'\t' read`, no JSON parser), and `--gate <N>` says whether
  wave N may start, with the stop codes of the checks that need only the plan folder. The skill calls the same gate in
  its step 1, so the script and the skill decide by the same code. The parked rules of P3 live in the same modes.

Why not a JSON outcome: the user chose a line format (index, Q4). Why not let the script parse the README itself: the
table parser and the status rules already live in `status_check.py` with tests; a second parser in bash would drift.

## Code A: `status_check.py`

Task A changes only `skills/wave-plan/scripts/status_check.py` and `skills/wave-plan/scripts/test_status_check.py`.
Standard library only; the script stays Python 3.9 compatible (no `match`, no `X | Y` annotations). Task D (wave 2)
implements `--replan`; task A only parses it and routes it to a stub.

### A1 · Command line and exit codes

Replace `main()` with an `argparse` parser (`prog="status_check.py"`):

| Arguments | Does | Exit |
|---|---|---|
| `<plan folder>` | the status check, exactly as today (same lines, same codes) | 0 clean · 1 violations · 2 error |
| `<plan folder> --outcome [--park F<k> …]` | prints the outcome lines (A4) | 0 · 2 error |
| `<plan folder> --gate <N> [--park F<k> …]` | prints the gate lines (A5) | 0 wave N may start · 1 it may not · 2 error |
| `<plan folder> --replan F<k> --base <commit> [--max-tasks <N>]` | calls `replan(folder, feature, base, max_tasks)` | its return value |

- `--outcome`, `--gate` and `--replan` are mutually exclusive (`add_mutually_exclusive_group`).
- `--park` takes one or more values (`nargs="+"`); each value may hold several IDs separated by commas
  (`--park F2,F3` and `--park F2 F3` are the same). `--park` without `--outcome` or `--gate` → `parser.error(...)`.
- `--base` is required with `--replan` and allowed only with it; `--max-tasks` (int, default 3) is allowed only with
  `--replan`. Violations → `parser.error(...)` (exit 2).
- `replan(folder, feature, base, max_tasks)` in task A: prints
  `status_check.py: --replan is not implemented yet` to stderr and returns 2. Task D replaces its body.
- Errors of the new modes (README missing or unreadable, a required table missing, `--gate` naming a wave that is not
  in "Waves") print one line `<path>:1: <message>` or `status_check.py: <message>` to stderr and return 2, as the plain
  mode does today.
- Update the module docstring to list the four forms.
- At the start of `main()`, when `sys.stdout.encoding` is not UTF-8, call
  `sys.stdout.reconfigure(encoding="utf-8")` and the same for `sys.stderr`: outcome lines carry `—` and status marks,
  which a Windows pipe in its legacy code page cannot encode.

### A2 · Parsing helpers

Keep `cells(line)`, `tables(lines, report)` and their behaviour. Change:

- `MARK = re.compile(r"⬜|🔄|👀|✅|⚠️|❌|➖|⏸️?")`; `mark(cell)` returns `"⏸"` for both `⏸` and `⏸️` (the
  variation selector U+FE0F is optional), every other mark unchanged. Do not strip U+FE0F from other marks: `⚠️`
  contains it.
- `problems(lines)` returns, per entry ID, the tuple `(line, opened, items, planned)`: `planned` is True when the
  entry's status starts with `→`. Update the unpacking in `check()`; `opened` keeps its meaning (status starts with
  `open` or `→`).
- New public helpers (task D reuses them):
  - `task_features(parsed)` → `dict` task ID → feature ID, from the "Feature" column of the "Tasks" rows (empty when
    the column is missing);
  - `entry_features(items, task_feature)` → `set` of feature IDs an entry concerns: every `("feature", F)` item, plus
    the feature of every `("task", T)` item that `task_feature` knows.
- New helper `parked(parsed, park)` → `set` of feature IDs: the Features rows whose mark is `⏸`, plus the IDs of
  `park` (already split at commas).
- Wave file of a wave: the "File" cell of its "Waves" row with backticks stripped, relative to the plan folder; when
  the column is missing or empty, `waves/w<NN>.md` (`NN` = the wave number with two digits). A missing file reads as
  empty text.
- Stop field of a wave, from its wave file: take the lines of the section that starts at the line `## Execution` and
  ends before the next line starting with `## `; drop empty lines and lines starting with `Merged ` or `Rejected `
  (the merge form appends those later); look at the last remaining line: `Stop <code>: …` → `<code>` (the second
  word without its trailing colon); a line starting with `Waiting: task mode` → `task-mode`; anything else, or no
  section → `-`.
- Dependencies of a wave, from its wave file: the line that starts with `Depends on:` and the lines after it up to the
  first empty line or heading; every match of `\bF\d+ merged\b` gives one feature ID that must be merged.

### A3 · Parked rules in the plain check

In `check()`, besides today's rules:

- `parked-fields` — a Features row whose mark is `⏸`: its `Waiting for` cell must start with `morning` and name at
  least one entry ID (`I\d+`) that is open (`opened` true). Otherwise one line
  `README.md:<line>: parked-fields: feature F<k> needs Waiting for "morning — <open entry IDs>"`.
  IDs it names that are closed or missing → `entry-names-closed`, as for ⚠️ items (detail
  `feature F<k> names closed or missing I<n>, …`).
- `parked-task` — a Tasks row whose mark is `⏸` while the Features row of its "Feature" cell is not `⏸` (only when
  the "Feature" column exists): `README.md:<line>: parked-task: task <ID> is ⏸ but feature F<k> is not ⏸ parked`.
- Unchanged: `waiting-missing` applies to a ⏸ feature as to any feature that is not merged or ➖; `entry-all-done`
  does not fire for an entry of a ⏸ item, because ⏸ is not one of ✅, 👀, ➖.

### A4 · `--outcome`

Prints the state of the plan, one item per line, fields separated by one tab character (written `<TAB>` below),
`-` for an empty field, in this order:

```
plan<TAB><slug>
wave<TAB><N><TAB><status word><TAB><stop field>
feature<TAB><ID><TAB><status word><TAB><Waiting for>
task<TAB><ID><TAB><feature><TAB><wave><TAB><status word>
entry<TAB><ID><TAB><open | planned><TAB><features>
next<TAB><N or ->
```

- `plan`: the slug from the README header, the first match of ``slug:\s*`?([A-Za-z0-9-]+)`?``; none → `-`.
- `wave`: one line per "Waves" row, in README order; the stop field as in A2.
- `feature`: one line per "Features" row; `Waiting for` as written (tabs replaced by spaces), empty → `-`.
- `task`: one line per "Tasks" row; feature and wave from its "Feature" and "Wave" cells (`-` when missing).
- `entry`: one line per entry of `problems.md` that is open or planned (closed entries are not printed), in file
  order; `planned` when its status starts with `→`, else `open`; features = `entry_features` sorted and joined with
  `,` (no spaces), `-` when empty.
- `next`: the first "Waves" row, in README order, whose mark is ⬜ or ❌ and which has a task (Tasks "Wave" cell equal
  to its "Wave" cell) whose mark is ⬜ or ❌ and whose feature is not in `parked(parsed, park)`; its number, or `-`.
- Status words, the same for every item: ⬜ `todo` · 🔄 `active` · 👀 `review` · ✅ `done` · ⚠️ `problem` ·
  ❌ `failed` · ➖ `dropped` · ⏸ `parked`; a cell without a mark → `-`.
- Rows with a wrong number of cells are skipped silently (the plain check reports them). Exit 0.

### A5 · `--gate <N>`

Decides whether wave N may start. Parked features = `parked(parsed, park)`. Unfinished = mark not in ✅, ⚠️, ➖.
Runnable task of wave N = its "Wave" cell is N, its mark is ⬜ or ❌, its feature is not parked. Checks, in this
order; each failure prints one line `stop<TAB><code><TAB><detail>`:

1. `wave-running` — every "Waves" row whose mark is 🔄: `wave <W> is running`.
2. `nothing-to-run` — wave N's mark is not ⬜ or ❌: `wave <N> is <word>`; otherwise, when it has no runnable task:
   `wave <N> has no task to run`.
3. `earlier-wave-open` — every "Waves" row before wave N in README order whose mark is not ✅, ⚠️ or ➖, unless it
   is exempt. Exempt: its unfinished tasks (Tasks rows of that wave whose mark is not ✅, ⚠️ or ➖) are at least one,
   and all of them belong to parked features. Detail: `wave <W>: <IDs>` listing its unfinished tasks outside the
   parked features (`, ` between IDs); when it has no unfinished task at all, `wave <W> is <word>`.
4. `feature-unmerged` — every feature named by `F<k> merged` in wave N's `Depends on:` (A2) whose Features row is not
   `✅ merged` (mark ✅ and the word `merged` in the cell): `F<k> is <word>`, or `F<k> is missing` without a row.
5. `open-problems` — every entry of `problems.md` that is open and not planned (status starts with `open`) and either
   concerns a feature of a runnable task of wave N, or concerns no feature at all and names `wave N` (an item
   `("wave", "<N>")`): `I<n> (<those features, ", " between>)`, or `I<n> (wave <N>)` for an entry of the second kind.
   An entry whose features are all parked never counts.

No failure → the single line `ok`, exit 0. At least one → exit 1. Wave N not in "Waves" → stderr, exit 2.

### A6 · Tests

Keep the 21 tests and the fixture `README` unchanged. Add a second fixture with the columns of the plan template and
a helper that writes extra files (wave files) next to `README.md` and `problems.md`. Fixture `NIGHT` (README):

```
# Night plan

- Plan: `plans/x/` · slug: `night-test` · tracking branch: `plan/night-test`

## Features

| ID | Slug | Title | Status | Waiting for | Merged |
|---|---|---|---|---|---|
| F1 | `one` | One | 🔄 | wave 2 | |
| F2 | `two` | Two | ⚠️ blocked I1 | I1 | |
| F3 | `three` | Three | ✅ merged | | abc123 |

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, B | ⚠️ I1 |
| 2 | `waves/w02.md` | C, D | ⬜ |
| 3 | `waves/w03.md` | E, G | ⬜ |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `a` | F1 | 1 | low | ✅ |
| B | `b` | F2 | 1 | medium | ⚠️ I1 |
| C | `c` | F1 | 2 | low | ⬜ |
| D | `d` | F2 | 2 | low | ⬜ |
| E | `e` | F1 | 3 | low | ⬜ |
| G | `g` | F2 | 3 | low | ⬜ |
```

`problems.md`: `# Open problems\nNext ID: I2\n\n- **[I1 · wave 1 / task B / feature F2] red after two attempts** — status: open\n`.
Wave files: `waves/w01.md` = `# Wave 1\n\nDepends on: nothing.\n\n## Execution\n\nStarted 2026-12-05 01:00.\n\nFinished 2026-12-05 01:30.\n`;
`waves/w02.md` = `# Wave 2\n\nDepends on: nothing.\n\n## Execution\nFilled in by wave-run.\n`;
`waves/w03.md` = `# Wave 3\n\nDepends on: F3 merged.\n\n## Execution\nFilled in by wave-run.\n`.

Tests (one method each; "lines" means the exact stdout lines, tabs written `\t`):

1. Plain check of `NIGHT` → exit 0, no output.
2. Parked clean: F2 row `⏸ parked` with `Waiting for` `morning — I1`, D and G `⏸` → plain check exit 0, no output;
   the same with `⏸️ parked` (U+FE0F after ⏸) → exit 0.
3. `parked-fields`: F2 `⏸ parked` with `Waiting for` `I1`, D and G `⏸` → exactly one line, rule `parked-fields`.
4. `parked-fields` with a closed entry: as 2 but I1's status `fixed in abc (task X)`, B `✅` and wave 1 `✅` →
   exactly two lines, one `parked-fields` and one `entry-names-closed`, exit 1.
5. `parked-task`: D `⏸` while F2 stays `⚠️ blocked I1` → exactly one line, rule `parked-task`.
6. `--outcome` on `NIGHT` → exit 0 and exactly these lines:
   `plan\tnight-test`, `wave\t1\tproblem\t-`, `wave\t2\ttodo\t-`, `wave\t3\ttodo\t-`, `feature\tF1\tactive\twave 2`,
   `feature\tF2\tproblem\tI1`, `feature\tF3\tdone\t-`, `task\tA\tF1\t1\tdone`, `task\tB\tF2\t1\tproblem`,
   `task\tC\tF1\t2\ttodo`, `task\tD\tF2\t2\ttodo`, `task\tE\tF1\t3\ttodo`, `task\tG\tF2\t3\ttodo`,
   `entry\tI1\topen\tF2`, `next\t2`.
7. Stop field: `waves/w01.md` Execution ending `Stop red-after-merge: B stayed red — next: /wave-plan x` followed by
   an empty line and `Merged 2026-12-05 02:00: F3 abc123` → the line `wave\t1\tproblem\tred-after-merge`; ending
   `Waiting: task mode B — next: …` → `wave\t1\tproblem\ttask-mode`.
8. `next` and `--park`: wave 2 `✅`, C `✅`, D `✅`, wave 3 `⬜` → `--outcome` gives `next\t3`; with `--park F1,F2`
   → `next\t-`; with `--park F1` → `next\t3` (G of F2 can run).
9. Planned entry: I1's status `→ task X (wave 4)` → `--outcome` gives `entry\tI1\tplanned\tF2`; `--gate 2` → lines
   `ok`, exit 0.
10. `--gate 2` on `NIGHT` → exactly `stop\topen-problems\tI1 (F2)`, exit 1; with `--park F2` → `ok`, exit 0.
11. `--gate 3` on `NIGHT` → exactly `stop\tearlier-wave-open\twave 2: C, D` and `stop\topen-problems\tI1 (F2)`, exit 1.
12. Parked exemption: wave 2 `❌`, C `✅`, D `⏸`, G `⏸`, F2 `⏸ parked` with `morning — I1` → `--gate 3` gives `ok`.
13. Not exempt without an unfinished task: wave 2 `❌`, C `✅`, D `✅` → `--gate 3` gives
    `stop\tearlier-wave-open\twave 2 is failed` among its lines, exit 1.
14. `feature-unmerged`: as 12 with F3's row `👀 review | review | |` → `--gate 3` gives exactly
    `stop\tfeature-unmerged\tF3 is review`, exit 1.
15. `nothing-to-run`: `--gate 1` → contains `stop\tnothing-to-run\twave 1 is problem`; `--gate 2 --park F1 F2` →
    exactly `stop\tnothing-to-run\twave 2 has no task to run`.
16. `wave-running`: wave 1 `🔄 since 2026-12-05 01:00` → `--gate 2` output contains `stop\twave-running\twave 1 is running`.
17. Errors, each exit 2: `--gate 9`; `--park F1` without a mode; `--outcome --gate 2`; `--base HEAD` without `--replan`.

## Text B: `skills/wave-run/SKILL.md` and `skills/wave-run/report.md`

Task B changes only these two files. Each item names an anchor in the file as it is on `main` and the exact new text.
Insert every block verbatim; change nothing else. `<TAB>` in B8 is written as the five characters `<TAB>`.

### B1 · frontmatter `description`

In the `description:` line, right after `Waves of different plans may run at the same time.` insert one space and:

```text
An unattended form ("/wave-run <plan> <N> unattended [park <F-IDs>]") serves a script that runs waves at night; it never asks, never merges and records every stop in git.
```

### B2 · arguments

Replace the whole paragraph that starts `Arguments: the plan folder and the wave number.` and ends
`(see `wave-run/merge.md`).` with:

````text
Arguments: the plan folder and the wave number. Without a number, take the wave on the `next` line of
`status_check.py <plan folder> --outcome` (the first wave with status ⬜ or ❌ that has a task to run, `layout.md`,
"Unattended runs"); if there is none but a feature is `👀 review`, offer the ready features for review (see
`wave-run/merge.md`). Without a folder, take the most recent plan folder in `plans/` (not under `archive/`) that has
unfinished waves or a `👀 review` feature, and name it to the user. Task-mode forms:
`/wave-run <plan folder> <N> task <ID>` · `$wave-run <plan folder> <N> task <ID>`. Merge form (the user approves
the named features after review): `/wave-run <plan folder> merge <F-IDs>` · `$wave-run <plan folder> merge <F-IDs>`
(see `wave-run/merge.md`). Unattended form, for a script that runs waves at night:
`/wave-run <plan folder> <N> unattended [park <F-IDs>]` · `$wave-run <plan folder> <N> unattended [park <F-IDs>]`
(see "Unattended form").
````

### B3 · "Model of work"

Right after the bullet that starts `- A feature whose tasks are all ✅ or ➖ and whose full check is green becomes`
(it ends `(step 10, `wave-run/merge.md`).`) insert:

```text
- A `⏸ parked` feature (`layout.md`, "Parked features") is set aside for the night by the unattended form: its ⏸
  tasks are never launched and its open entries raise no stop until a re-plan clears it.
```

### B4 · "Hard rules"

Right after the bullet `- Never push.` insert:

```text
- **The unattended form never asks the user anything**, never merges anything into the main branch and never
  archives (see "Unattended form").
```

### B5 · "Stops", first paragraph

The first paragraph of "Stops" ends with `` `Plan <plan>: plan defect I<n>`; the wave stays ⬜. `` Right after
`the wave stays ⬜.` insert one space and:

```text
In the unattended form every stop except `wave-running` is recorded, also one before the wave started (see "Unattended form").
```

### B6 · "Stops" table

Replace these four rows (code cell unchanged, the other cells as shown):

```text
| `earlier-wave-open` | the gate (step 1) finds an earlier wave that is not ✅, ⚠️ or ➖ and holds a task that is not ✅, ⚠️ or ➖ outside the parked features | run or re-plan that wave |
| `open-problems` | open entries concern this wave and the user said stop; unattended: an entry with `status: open` concerns a feature of this wave that is not parked | `/wave-plan <plan folder>`<br>`$wave-plan <plan folder>` |
| `capability-missing` | a needed capability is missing and task mode cannot help; unattended: a task needs task mode | see "Environment capabilities" |
| `nothing-to-run` | no wave is ⬜ or ❌ and no feature is `👀 review`; or the gate finds no task to run in the named wave | `/wave-status <plan folder>`<br>`$wave-status <plan folder>` |
```

### B7 · new section "Unattended form"

Insert this section right before the line `## Steps` (after the paragraph of "Fix loop"), with one blank line before
and after it:

````text
## Unattended form

`/wave-run <plan folder> <N> unattended [park <F-IDs>]` · `$wave-run <plan folder> <N> unattended [park <F-IDs>]`
runs wave N for a script that drives waves at night, one fresh session per wave (`layout.md`, "Unattended runs").
`park` takes feature IDs separated by commas or spaces. The run follows every step as written, except at the points
below. It never asks anything, never merges anything into the main branch, never archives and never pushes. The
script reads the outcome from git with `status_check.py --outcome`, not from the report.

| Point | Unattended answer |
|---|---|
| step 1, the gate prints `open-problems` (an entry with `status: open` of a feature of this wave that is not parked) | stop `open-problems`; entries `→ task …` and entries of parked features never stop the wave |
| step 1, task branches or worktrees of this wave exist | neither reuse nor delete them: stop `leftover-branches` |
| step 1, a task needs task mode (no subagent of its tier, or a tool of its `Needs`) | stop `capability-missing`, naming the task |
| step 2 | the "wave N started" commit also records `park` ("Parking" below) and the merges step 1 found |
| step 3, a feature check is red before the wave | a new entry `[I<n> · wave <N> / feature F<k>] check red before the wave: <failing tests>`, `status: open`; the feature's tasks of this wave are skipped; no stop |
| step 5, an out-of-scope edit or unusable direct work | the entry of step 5; the task is not merged: a task branch stays unmerged with its worktree, a direct task is undone with `git revert --no-edit H..HEAD`; the task is ⚠️ and its dependants are skipped; no question |
| step 6, a conflict that would change a plan solution | `git merge --abort` in the feature worktree; a new entry naming the solution file and both tasks; the task is ⚠️, its branch and worktree kept, and its dependants are skipped; no stop |
| fix loop, a task still red after 2 attempts | the task is ⚠️ with its entry and its dependants are skipped; no stop `red-after-merge` |
| step 8 | no merge of the tracking branch into the main branch, no archive |
| steps 9 and 10 | the report has no merge question; a `👀 review` feature keeps `Waiting for: review` |

Every stop of this form is recorded in git, also one before the wave started: the wave file's Execution ends with
`Finished <YYYY-MM-DD HH:MM>.` and the stop line, committed on the tracking branch as `Plan <plan>: wave <N> stopped`
(tracking worktree as in step 2). A wave that had not started stays ⬜. Only `wave-running` writes nothing: another
run holds the lock.

**Skipped task.** It is not launched and gets no worktree. README "Tasks": `⚠️ I<n> (skipped)`, naming the entry that
blocks it. A dependant is a task whose `After` names the skipped or failed task, directly or through another
dependant; it names the entry of the task it waits for. The wave is ⚠️ with those entries; a re-plan reschedules
skipped tasks.

**Parking.** For each feature that `park` names: when it has a task that is not ✅, ➖ or ⏸, it becomes `⏸ parked`
with `Waiting for: morning — <IDs of its entries that are open or → task …>`, and each of its ⬜ tasks, in this wave
and in every later wave, becomes ⏸. A named feature with no entry of its own first gets one,
`[I<n> · wave <N> / feature F<k>] parked by the caller without an entry of its own; the caller's report gives the reason`,
`status: open`. A named feature without such a task keeps its row, and the Execution notes
`park F<k> ignored: <its status>`. A feature already ⏸ stays ⏸ whether `park` names it or not; only a re-plan
clears it (`layout.md`, "Parked features").
````

### B8 · step 1

Replace the bullet

```text
- All earlier waves of this plan are ✅, ⚠️ or ➖ on the tracking branch. Otherwise stop `earlier-wave-open` and
  say which one. Waves of the same plan never run in parallel; waves of different plans may.
```

with

```text
- **Gate.** Run `python <wave skills folder>/wave-plan/scripts/status_check.py <plan folder> --gate <N>` (absolute
  script path, `layout.md`, "Skill paths"; in the tracking worktree, or the main checkout when there is none), adding
  `--park <F-IDs>` in the unattended form. It prints `ok`, or one line `stop<TAB><code><TAB><detail>` per failed
  check (`layout.md`, "Unattended runs"). `earlier-wave-open` and `nothing-to-run` stop the wave, naming the wave or
  tasks of the detail; `wave-running`, `feature-unmerged` and `open-problems` are decided by their own bullets of this
  step. Waves of the same plan never run in parallel; waves of different plans may. Without Python, apply the rules
  of `layout.md`, "Parked features", by hand.
```

Replace the whole bullet

```text
- Open entries in `problems.md` (if any) that concern this wave's tasks or their features (and are not `→` a task
  of this wave): show them and ask whether to proceed. If the user declines, stop `open-problems`.
```

with

```text
- Open entries in `problems.md` (if any) that concern this wave's tasks or their features (and are not `→` a task
  of this wave, and not of a parked feature): show them and ask whether to proceed. If the user declines, stop
  `open-problems`.
```

### B9 · step 2

In the bullet that starts `- In the README set the wave to`, replace `its tasks to 🔄 in "Tasks",` with:

```text
its tasks to 🔄 in "Tasks" (not a ⏸ or ➖ task),
```

and in the same bullet, between `` branch: `Plan <plan>: wave <N> started`. `` and
`A task-mode resume keeps the existing start record.`, insert:

```text
In the unattended form the same commit records `park` ("Unattended form", "Parking").
```

### B10 · step 3

Replace `For each feature that has a task in this wave:` with:

```text
For each feature that has a task to run in this wave (not ⏸ or ➖):
```

### B11 · step 4

In the table row that starts `| Launch groups |`, right after `run one after another with the same worktrees and checks.`
insert one space and:

```text
A ⏸ or ➖ task is never launched; in an `After` it counts as met.
```

### B12 · step 8

1. Replace `- README "Waves": ✅ — all tasks ✅ and checks green;` with:

   ```text
   - README "Waves", counting only tasks that are not ⏸ or ➖: ✅ — all tasks ✅ and checks green;
   ```

2. Right after the sub-bullet that starts `  - ⚠️ blocked — one of its tasks is ⚠️ or ❌,` (it ends
   `or the user explicitly says to merge it as is.`) insert:

   ```text
     - ⏸ parked — set by the unattended form ("Unattended form", "Parking"); it stays until a re-plan clears it;
   ```

3. In the bullet that starts `- Update `Waiting for` of every feature with a task in this wave:`, replace
   `or `user: <question>`.` with:

   ```text
   `morning — I<n>, …` (parked), or `user: <question>`.
   ```

4. Replace `Archive if eligible (`layout.md`, "Archive").` with:

   ```text
   Archive if eligible (`layout.md`, "Archive"), never in the unattended form.
   ```

5. Replace `- Only if step 1 recorded a merge, make **one**` with:

   ```text
   - Only if step 1 recorded a merge, and never in the unattended form, make **one**
   ```

### B13 · step 10

Right after the heading `### 10. Ask about each ready feature` and its blank line, insert this paragraph and a blank
line:

```text
Not in the unattended form: there a `👀 review` feature keeps `Waiting for: review`, and the report has no merge
question.
```

### B14 · `skills/wave-run/report.md`

1. In the row `| Problems | always | …`, replace `; `none` when there is nothing |` with:

   ```text
   ; the features this run parked (`F<k> ⏸ morning — I<n>`); `none` when there is nothing |
   ```

2. Replace the row that starts `| Merge question | a feature is `👀 review` |` with:

   ```text
   | Merge question | a feature is `👀 review`, and the run is not unattended | one line per `👀 review` feature, as in the template (`SKILL.md` step 10) |
   ```

## Limits

- The gate reads only the plan folder. A feature the user merged with their own `git merge` counts as merged for
  `feature-unmerged` only once a `wave-run` recorded it (step 1's repair). The skill lifts that stop after its repair;
  the night script sees it as a stop until a run by day records the merge.
- Stops that need the environment (`leftover-branches`, `tier-missing`, `capability-missing`) are decided by the
  skill, not the gate; in the unattended form they are recorded in the wave file, so `--outcome` shows them.
- A session killed in the middle of a wave leaves the wave 🔄: `--outcome` shows `active`, the gate `wave-running`.
  Releasing that lock stays the user's decision (`layout.md`, "Running waves").

## Acceptance tests

1. `python skills/wave-plan/scripts/test_status_check.py` → every test OK: the 21 old ones unchanged and the 17 of A6
   (task D adds its own later).
2. `for p in examples/*/; do python skills/wave-plan/scripts/status_check.py "${p%/}" || exit 1; done` → exit 0, no
   output; `python skills/wave-plan/scripts/status_check.py plans/2026-12-05-back-to-basics/plan-1` → exit 0.
3. `python skills/wave-plan/scripts/status_check.py plans/2026-12-05-back-to-basics/plan-1 --outcome` → exit 0 and
   exactly: `plan\tback-to-basics-p1`, `wave\t1\tdone\t-`, `wave\t2\tdone\t-`, `feature\tF1\tdone\t-`,
   `task\tA\tF1\t1\tdone` … `task\tF\tF1\t2\tdone` (six task lines, A–F), `next\t-`.
4. `… plan-1 --gate 2` → exactly `stop\tnothing-to-run\twave 2 is done`, exit 1.
5. `skills/wave-run/SKILL.md` has the heading `## Unattended form`, the line that starts `- **Gate.** Run`, the
   bullet `- **The unattended form never asks the user anything**`; `grep -c "unattended" skills/wave-run/report.md`
   prints 1.
6. `git grep -n -i -E "autonomous|wave-auto|integration/" -- skills ':!skills/wave-plan/CHANGELOG.md'` prints nothing.
