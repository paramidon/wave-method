# P3. A feature status `⏸ parked`: its tasks skipped, no stops, checked by code

User problem: a feature status `⏸ parked` with `Waiting for: morning — <problem IDs>`; the unattended form takes
`park <F-IDs>`; parked tasks are skipped and marked ⏸; their problems raise no stop; `earlier-wave-open` does not
block on parked tasks, checked in `status_check.py`; a re-plan by day moves the parked feature's unfinished tasks to
the end and clears ⏸; `wave-status` shows parked features · feature F1

## Cause

The status sets of `skills/wave-plan/layout.md` ("Statuses", `:164–181`) have no state for "stopped for tonight, not
broken". A ⚠️ feature raises the question `open-problems` in every later wave that has one of its tasks
(`skills/wave-run/SKILL.md:152–153`), and an earlier wave that is not ✅, ⚠️ or ➖ blocks every later wave
(`earlier-wave-open`, `skills/wave-run/SKILL.md:144–145`); that rule exists only as skill text. So one failing
feature stops the whole plan for the night.

## Approach

- `⏸ parked` becomes a feature status and a task status. A parked feature always names at least one open entry in
  `Waiting for: morning — I<n>, …`, so the day re-plan knows what to fix; its ⬜ tasks become ⏸; its other tasks keep
  their status (a ⚠️ task keeps naming its entry). Parking is written only by the unattended form of `wave-run`
  (P2, "Parking"), in the "wave N started" commit, and cleared only by a re-plan.
- ⏸ is not a problem mark: the status check does not ask an open entry for it the way it does for ⚠️ and ❌, but it
  checks that a ⏸ feature names an open entry (`parked-fields`) and that a ⏸ task belongs to a ⏸ feature
  (`parked-task`). An entry of a ⏸ feature is not "all done", so `entry-all-done` never fires for it.
- The wave gate moves into code: `status_check.py --gate <N> [--park <F-IDs>]` (P2, "Code A", A5) holds the new rule
  of `earlier-wave-open` and the parked exceptions of `open-problems` and `nothing-to-run`; `wave-run` step 1 and the
  night script call it.
- A wave keeps its status set. A wave whose unfinished tasks are all ⏸ stays ⬜: it does not block later waves
  (exempt in the gate) and `--outcome` does not name it as `next`; the day re-plan moves its tasks and the wave becomes
  `➖ dropped`. A wave where some tasks ran gets ✅ or ⚠️ by the tasks that ran (P2, B12).
- The day re-plan of a parked feature uses the same operation as the night re-plan: "Moving unfinished tasks"
  (P4, "Text C", C3).

Why the exemption needs at least one unfinished task: a ❌ wave whose tasks are all ✅ or ⚠️ stopped for another reason
(a red check, a conflict) and must still be re-run or re-planned, as in v2.12.0; only parked tasks are a reason to
look past a wave. Why no wave status ⏸: a wave that never ran stays ⬜, and the gate already looks at its tasks.

## Rules

| Item | Rule |
|---|---|
| feature `⏸ parked` | `Waiting for` = `morning — I<n>, …`, naming at least one open entry (`status: open` or `→ task …`); never merged; `--outcome` word `parked` |
| task `⏸` | its feature is ⏸; it was ⬜ when the feature was parked; never launched; in an `After` it counts as met |
| earlier wave W before wave N | blocks when W is not ✅, ⚠️ or ➖, unless W has at least one task that is not ✅, ⚠️ or ➖ and every such task belongs to a parked feature |
| open entries | an entry of a parked feature never raises `open-problems` |
| a wave that names `F<k> merged` | waits for F<k> as before, also when F<k> is parked |
| re-plan by day | moves the feature's ⬜ and ⏸ tasks to new waves at the end, plans fixes for its entries, clears ⏸ |

Parked features for the gate and `--outcome` = the Features rows marked ⏸ plus the features of `--park` (the
unattended form passes its `park` list before the "started" commit has recorded it).

## Text E: `skills/wave-plan/layout.md`, `skills/wave-status/SKILL.md`, `skills/wave-plan/CHANGELOG.md`

Task E changes only these three files. Each item names an anchor in the file as it is on `main` and the exact new
text. Insert every block verbatim; change nothing else.

### E1 · `layout.md`, "Statuses" table

Replace the rows `| Task | …` and `| Feature | …` with:

```text
| Task | ⬜ not started · 🔄 in progress · ✅ done · ⚠️ open problem · ❌ not done · ➖ superseded by X / dropped · ⏸ parked (its feature is parked) |
| Feature | ⬜ not started · 🔄 in progress · 👀 review · ✅ merged · ⚠️ blocked · ➖ dropped · ⏸ parked |
```

### E2 · `layout.md`, `Waiting for`

In the paragraph that starts `Every feature that is not `✅ merged` or ➖ has a `Waiting for` cell:`, replace
``main-dirty` (approved, the main checkout was not ready for the merge), `user: <question>`.`` with:

```text
`main-dirty` (approved, the main checkout was not ready for the merge), `morning — I<n>, …` (parked, waits for a re-plan by day: "Parked features"), `user: <question>`.
```

### E3 · `layout.md`, status check

In the bullet that starts `- **Status check** (run by `wave-run` in step 8`, right after
`and for a feature that is not ✅ merged but has a `Merged` hash.` insert one space and:

```text
It reports `parked-fields` for a ⏸ feature whose `Waiting for` is not `morning — ` followed by at least one open entry, and `parked-task` for a ⏸ task whose feature is not ⏸.
```

### E4 · `layout.md`, two new sections

Insert these two sections right before the heading `## Problem log` (after the last bullet of "Running waves", with
one blank line before and after each section):

````text
## Parked features

A feature is `⏸ parked` when a script that runs waves at night has set it aside for the night (`wave-run`,
"Unattended form", "Parking"): its fix failed again, or its night re-plan broke a limit. It is not a defect of the
plan: the other features keep running.

- Its row: `⏸ parked`, `Waiting for: morning — I<n>, …`, naming its entries that are open or `→ task …`; they stay
  open and raise no stop. Its tasks that were ⬜ become ⏸; its other tasks keep their status.
- `wave-run` never launches a ⏸ task, and a wave's status counts only the tasks that are not ⏸ or ➖. A wave whose
  unfinished tasks are all ⏸ stays ⬜.
- An earlier wave that is not ✅, ⚠️ or ➖ does not block a later wave when it holds at least one task that is not
  ✅, ⚠️ or ➖ and every such task belongs to a parked feature.
- Only a re-plan clears ⏸ (`wave-plan`, "Re-planning"): it plans fixes for the feature's entries and moves its
  unfinished tasks into new waves at the end of the plan. A wave whose file names `F<k> merged` waits for F<k> as
  before, also when F<k> is parked.
- `status_check.py <plan folder> --gate <N> [--park <F-IDs>]` applies these rules ("Unattended runs").

## Unattended runs

A script may run waves at night, with no one to answer: one fresh `claude -p` session per step, and every decision
that needs counting or ordering made by the script. Two skill forms serve it; both never ask, never merge anything
into the main branch and never push, and every stop they make is in git:

- `/wave-run <plan folder> <N> unattended [park <F-IDs>]` (`wave-run`, "Unattended form");
- `/wave-plan <plan folder> replan F<k> unattended [max <N>]` (`wave-plan`, "Unattended re-plan").

The script reads the outcome from git with `status_check.py` (absolute path, "Skill paths"), never from the
session's text:

| Command | Prints | Exit |
|---|---|---|
| `status_check.py <plan folder>` | the status check ("Statuses") | 0 clean · 1 violations · 2 error |
| `… --outcome [--park <F-IDs>]` | the outcome lines below | 0 · 2 error |
| `… --gate <N> [--park <F-IDs>]` | `ok`, or one line `stop<TAB><code><TAB><detail>` per failed check: `wave-running`, `nothing-to-run`, `earlier-wave-open`, `feature-unmerged`, `open-problems` | 0 wave N may start · 1 it may not · 2 error |
| `… --replan F<k> --base <commit> [--max-tasks <N>]` | `<rule>: <detail>` per broken limit of a re-plan (`wave-plan`, "Unattended re-plan") | 0 within limits · 1 broken · 2 error |

Outcome lines have fields separated by one tab character (written `<TAB>` below) and `-` for an empty field.
Statuses are words: ⬜ `todo`, 🔄 `active`, 👀 `review`, ✅ `done`, ⚠️ `problem`, ❌ `failed`, ➖ `dropped`, ⏸ `parked`.

```
plan<TAB><slug>
wave<TAB><N><TAB><status><TAB><stop code that ends its Execution, task-mode for a task-mode wait, or ->
feature<TAB><ID><TAB><status><TAB><Waiting for>
task<TAB><ID><TAB><feature><TAB><wave><TAB><status>
entry<TAB><ID><TAB><open | planned><TAB><features it concerns, comma-separated>
next<TAB><the first wave with a task to run, or ->
```
````

### E5 · `skills/wave-status/SKILL.md`

1. Replace the last two lines of the bullet that starts `- The feature table below,`:

   ```text
     status ✅, over its tasks that are not ➖ (`—` when none). Add the failing task IDs after it for ⚠️ and ❌ tasks
     (`2/4 · ⚠️ B`).
   ```

   with:

   ```text
     status ✅, over its tasks that are not ➖ (`—` when none). Add the IDs of its ⚠️, ❌ and ⏸ tasks after it
     (`2/4 · ⚠️ B · ⏸ C`).
   ```

2. Right after the bullet that starts `- `Merged, not recorded:`` (two lines, ending `records it.`) insert:

   ```text
   - `Parked:` one line per `⏸ parked` feature, `F<k> <title> — morning — I<n>: <essence of the entry>` for each
     entry its `Waiting for` names (the essence from the entry header); a re-plan by day clears it:
     `/wave-plan <plan folder>` · `$wave-plan <plan folder>`. Omit the line when no feature is parked.
   ```

3. Replace the first two lines of the bullet that starts `- `Inconsistencies:``:

   ```text
   - `Inconsistencies:` a ⚠️/❌ item that names no open entry; an open entry whose items are all ✅ or ➖ (the
     status check of `layout.md`, "Statuses").
   ```

   with:

   ```text
   - `Inconsistencies:` a ⚠️/❌ item that names no open entry; an open entry whose items are all ✅ or ➖; a ⏸ feature
     that names no open entry as `morning — I<n>`; a ⏸ task of a feature that is not ⏸ (the status check of
     `layout.md`, "Statuses").
   ```

4. Replace the line `5. The first ⬜ wave whose earlier waves are ✅, ⚠️ or ➖:` with:

   ```text
   5. The wave on the `next` line of `status_check.py <plan folder> --outcome` when
      `status_check.py <plan folder> --gate <N>` prints `ok` (both read-only; without Python, the first ⬜ wave
      whose earlier waves are ✅, ⚠️ or ➖ or hold only unfinished tasks of parked features, `layout.md`,
      "Parked features"):
   ```

### E6 · `skills/wave-plan/CHANGELOG.md`

At the end of the `- Unreleased — …` entry, right after `and the triage answer ends with a night schedule.`, insert a
line break and these lines, indented by two spaces like the rest of the entry:

```text
  For a script that runs waves at night: `wave-run <plan> <N> unattended [park <F-IDs>]` never asks, never merges and
  records every stop in git; a feature can be `⏸ parked` for the night, its tasks skipped and its entries raising no
  stop, until a re-plan by day moves its unfinished tasks to the end; `wave-plan <plan> replan F<k> unattended
  [max <N>]` re-plans one feature in appended waves only; `status_check.py` gains `--outcome`, `--gate` and
  `--replan`, which the script reads instead of the session's text.
```

## Acceptance tests

1. Tests 2–5 and 8, 12 of P2, "Code A", A6 pass (parked rules, `next` and the gate exemption).
2. `skills/wave-plan/layout.md` has the headings `## Parked features` and `## Unattended runs`, in this order right
   before `## Problem log`; its "Statuses" table has `⏸ parked` in the rows `Task` and `Feature`; the status check
   bullet names `parked-fields` and `parked-task`.
3. `skills/wave-status/SKILL.md` has a bullet starting `` - `Parked:` ``, the text `⏸ C` and the words
   `--gate <N>` in rule 5.
4. `skills/wave-plan/CHANGELOG.md`: the first entry still starts `- Unreleased —` and contains `unattended`; no other
   entry changed (`git diff` shows only added lines).
5. Every Markdown table of the changed files has a blank line before and after it (`layout.md`, "Markdown rules").
6. `git grep -n -i -E "autonomous|wave-auto|integration/" -- skills ':!skills/wave-plan/CHANGELOG.md'` prints nothing.
