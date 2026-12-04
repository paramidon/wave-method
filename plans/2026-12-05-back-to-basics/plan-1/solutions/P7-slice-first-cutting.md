# P7. Triage and planning cut vertical slices; triage prints a night schedule

User problem: `wave-triage` and `wave-plan` cut the work so that night runs do not wait on each other, and the triage
answer prints a night schedule · feature F1

## Cause

`wave-triage` step 5 splits a dependency group that does not fit one part "at the dependency with the fewest shared
files" (v2.12.0 `skills/wave-triage/SKILL.md:120`): a cut by files, not by what the user can try, so a later part waits
for a merge, which is the next day at the earliest. Its answer (step 8, `:223–228`) only says which commands run now.
`wave-plan` step 4 (`skills/wave-plan/SKILL.md:117–121`) offers an `F<k> merged` dependency and one feature as equal
choices, and step 6 (`:161`) plans the review wait in the middle of the plan.

## Approach

Change only the text of the two skills and the README's triage paragraph. Three rules for triage (dependent work
stays in one part; split into vertical slices, never layers; a foundation that several problems need gets its own
first part) become part of the deterministic procedure of step 5, and its answer gains a night schedule read from the
"Plan when" column. In `wave-plan`, features whose code depends on each other become one feature; an `F<k> merged`
dependency remains only when the user asks to review one feature on its own. No new number: `difficulty.md` and its
part budget stay as they are (a feature is bounded by the part's ~12 tasks).

Why not a size limit for one feature (for example 8 tasks): it would add a number that `wave-plan` does not read for
an index part, and the user's rule names only one exception, "when one feature can hold the work"; the part budget
already keeps every feature within one plan.

## E. `skills/wave-triage/SKILL.md` and `README.md`

The file is the v2.12.0 text plus fix T1 of P1 (step 4); the anchors below are in steps 5, 7 and 8.

### E1 · step 5

Replace the whole of step 5, from the heading `### 5. Split into parts` up to (not including) the heading
`### 6. Index and record templates`, with:

````text
### 5. Split into parts
A part = one wave-plan run in a fresh session = one plan folder. Every part stays within the
"Part budget" of `wave-triage/difficulty.md` (points, `high` limits, expected features and tasks).

Cut so that parts do not wait on each other. A part marked "plan after part K is merged" can be planned only after the
user has reviewed and merged part K, the next day at the earliest, so every such mark costs a day:

- **Dependent work stays together.** A problem that needs another problem's code goes into the same part, never into
  a later part that waits for a merge, as long as one part can hold both; `wave-plan` then puts them into one feature.
- **Vertical slices, not layers.** When a group must be split, each piece is a slice the user can try end to end (a
  command, a screen, a report that works), never a layer (the data model in one part, the code that uses it in the
  next).
- **A foundation goes first, on its own.** A problem that two or more other problems of its group need, and that
  needs none of them, is a foundation. When its group does not fit one part, the foundation gets a small part of its
  own, placed first, so that one merge unblocks every problem that needs it.

Use this deterministic procedure:

1. Dependency groups = connected components of confirmed dependencies.
2. Sort groups: groups containing a `high` problem first (by number of `high`, then points, descending), then
   by points descending.
3. Fill parts in that order: a group goes into the first part where it fits the part budget of `difficulty.md`,
   otherwise into a new part; a group larger than one part is split first (rule 4).
4. Split a group larger than one part: (a) its foundations go into a new part, first; a problem that needs nothing
   but these foundations may join that part while it fits the budget; (b) the rest is cut into vertical slices, at
   the dependency with the fewest shared files among the cuts that leave every piece testable end to end; (c) only
   when no such cut exists, at the dependency with the fewest shared files. Every piece after the first is marked
   **"plan after part K is merged"**, K being the last part whose code it needs. It goes only into a part numbered
   after part K: the first such part where it fits, otherwise a new part. Its plan must be written against code that
   already contains part K, or its `file:line` references will be stale.
5. Fill the remaining room of each part with `low` problems that have no dependencies.
6. Part numbers follow the final order.

Give each part a plan slug, unique in `plans/`: `<topic>-p<K>`. Its plan folder will be
`plans/<date>-<topic>/plan-<K>/`. A problem that alone exceeds the budget: follow the last rule of "Part budget"
and ask the user.
````

### E2 · step 7, self-check

Right after the bullet `- Every dependency between parts is either inside one part or marked "after part K is
merged".` insert:

```text
- Every split group follows rule 4 of step 5: foundations first, then vertical slices; every "after part K is merged"
  mark names the last part whose code its piece needs.
```

### E3 · step 8, the night schedule

In step 8, right after the bullet that ends `say which can be run now (in parallel, in any order) and which only
after a given part is merged;` (three lines, starting `- **the next commands**`), insert this bullet at the same
indentation:

````text
  - **the night schedule**, read from the "Plan when" column: one line `Tonight: part <a>, then part <b>, …` with
    the parts marked `now` in part order (plan them today; their waves run tonight in that order), then one line
    `After part <K> is merged: part <M>, …` for each part K that other parts wait for, in the order of K. A part that
    waits for a merge is planned the next day at the earliest, never at night. For example:

    ```text
    Tonight: part 1, then part 2
    After part 1 is merged: part 3
    After part 3 is merged: part 4
    ```

````

The blank line after the inner fenced block separates it from the next bullet
(`- "after a part's plan is written, …`).

### E4 · `README.md`, section "A long backlog"

Replace the sentence `Parts without dependencies can be planned in parallel.` with `Parts without dependencies can be
planned in parallel. The answer ends with a night schedule: the parts you can plan today and run tonight, in order,
and the parts that wait for a merge until the next day.` Keep the paragraph's other lines as they are; wrap the new
text at about 120 characters like its neighbours.

## F. `skills/wave-plan/SKILL.md` and the changelog

The file is the v2.12.0 text (task B of wave 1 restored it).

### F1 · step 4, the first bullet and a new bullet after it

Replace the bullet

```text
- Group the problems into features F1, F2, …: a feature is the smallest set of changes that makes sense in the
  main branch on its own — working, tested, nothing half-wired. Usually one P = one feature; several P go
  into one feature when one is useless or broken without the other.
```

with these two bullets:

```text
- Group the problems into features F1, F2, …: a feature is the smallest set of changes that makes sense in the
  main branch on its own — working, tested, nothing half-wired. Usually one P = one feature; several P go
  into one feature when one is useless or broken without the other, or when one needs the other's code (the last
  rule of this step).
- **Vertical slices, not layers.** A feature is a slice the user can try end to end: a command that works, a screen
  that shows real data, a report that is written. Never cut features by layer (the data model in F1, the code that
  uses it in F2): a layer alone gives the user nothing to try, and the next layer waits for its merge.
```

### F2 · step 4, "No hidden dependencies between features"

Replace the bullet

```text
- **No hidden dependencies between features.** If a task of F2 needs code of F1, then either all tasks of F1
  are in waves before that task and the wave file of that task names `F1 merged` in its `Depends on:` line, or
  F1 and F2 are one feature. F1 reaches the main branch only after the user's review, so `wave-run` stops that
  wave (`feature-unmerged`) until F1 is merged, then merges the main branch into F2's branch. Never let F2's
  branch take F1's code any other way: each feature branch holds only its own feature.
```

with

```text
- **No hidden dependencies between features.** If a task of F2 needs code of F1, F1 and F2 are one feature: an
  `F1 merged` dependency stops the plan until the user has reviewed and merged F1, so a night run waits for the next
  day. Keep them apart only when the user asks to review F1 on its own; then all tasks of F1 are in waves before that
  task, the wave file of that task names `F1 merged` in its `Depends on:` line, and README "Assumptions" says that
  the user asked for it. `wave-run` stops that wave (`feature-unmerged`) until F1 is merged, then merges the main
  branch into F2's branch. Never let F2's branch take F1's code any other way: each feature branch holds only its own
  feature.
```

### F3 · step 8, self-check

Replace the bullet

```text
- No file overlaps inside a wave; dependencies cross waves or use `After`; no hidden cross-feature dependency:
  every one is `F<k> merged` in the `Depends on:` line of the wave that needs it.
```

with

```text
- No file overlaps inside a wave; dependencies cross waves or use `After`; no hidden cross-feature dependency:
  features whose code depends on each other are one feature, or the user asked to review one of them first and the
  wave that needs it names `F<k> merged` in its `Depends on:` line.
- Every feature is a vertical slice: its "How to try" line is something the user can do by hand, or one command,
  with only this feature and the features it waits for merged.
```

Step 6 keeps its sentence "Put a wave that needs `F<k> merged` as late as the order allows": it still holds for a
dependency the user asked for.

### Changelog

Append this sentence to the end of the `- Unreleased — …` entry of `skills/wave-plan/CHANGELOG.md` (the entry wave 1
wrote; its last sentence ends `so it runs only `low` tasks.`), as a continuation of the same list item, wrapped at
about 120 characters with two spaces of indentation:

```text
`wave-triage` and `wave-plan` cut vertical slices: dependent work stays in one part and one feature, a foundation
that several problems need gets its own first part, and the triage answer ends with a night schedule.
```

## Limits

- `skills/wave-triage/difficulty.md`, `skills/wave-plan/layout.md` and `skills/wave-plan/templates.md` do not change.
- Steps 1–4 and 6–8 of `wave-triage`, apart from E2 and E3, keep their text; the record and index templates of step 6
  do not change: the night schedule is part of the answer, not a file.
- Every inserted block is verbatim; Markdown rules of `skills/wave-plan/layout.md` hold (a blank line before and after
  every list and fenced block).

## Acceptance tests

1. `git grep -c -F '<marker>' -- <file>` prints at least 1 for each marker:

   | File | Markers |
   |---|---|
   | `skills/wave-triage/SKILL.md` | `**Dependent work stays together.**` · `**Vertical slices, not layers.**` · `**A foundation goes first, on its own.**` · `(a) its foundations go into a new part, first` · `Every split group follows rule 4 of step 5` · `**the night schedule**` · `After part 1 is merged: part 3` |
   | `README.md` | `The answer ends with a night schedule` |
   | `skills/wave-plan/SKILL.md` | `**Vertical slices, not layers.**` · `or when one needs the other's code` · `Keep them apart only when the user asks to review F1 on its own` · `Every feature is a vertical slice` |
   | `skills/wave-plan/CHANGELOG.md` | `the triage answer ends with a night schedule` |

2. The old rules are gone: `git grep -n -F 'split at the dependency with the fewest shared files;' -- skills/wave-triage/SKILL.md`
   and `git grep -n -F 'then either all tasks of F1' -- skills/wave-plan/SKILL.md` print nothing.
3. `git diff --check` prints nothing; `git diff --stat` of the task touches only its two files.
4. Reading check: in `skills/wave-triage/SKILL.md` step 5 the procedure has six numbered steps, and step 8 lists the
   night schedule between the next commands and the `/wave-run` line.
