# Plan folders, statuses and the problem log

Part of the shared reference of the wave skills (`wave-plan/layout.md`, "Files of this reference").

## Folders

```
plans/
  <date>-<topic>/              a triage index and the plans of its parts
    index.md
    triage/                   records `P<n>.md` of a large index; absent for at most 8 problems
    plan-1/  plan-2/  …        one plan folder per part K of the index (plan slug <topic>-p<K>)
  <date>-<slug>/               a plan made from a raw list (no index)
  archive/                     finished plans and indexes, moved here unchanged
```

- `<date>` is `YYYY-MM-DD` of creation. A plan is addressed by its folder: `plans/2026-11-02-hop-tuning`, `plans/2026-11-02-viewer-polish/plan-2`.
- Plan slugs (2–4 kebab-case words) are unique across `plans/` including `archive/`: branch names are built from them.

## Files of a plan folder
A file is created only when it has content. The smallest plan is `README.md` plus its wave files.

| File | Holds | Created |
|---|---|---|
| `README.md` | header, Features / Waves / Tasks tables, one line per user problem, how to try each feature, known failures, assumptions; ≤ 150 lines | always |
| `waves/w<NN>.md` | one wave (`w01`, `w02`, …): its task table, dependencies, full task prompts; after it ran: its execution log and the closed problems found in it | one per wave |
| `solutions/P<n>-<slug>.md` | the design of one `medium` or `high` user problem (Cause, Approach, API, Algorithm, Limits, Acceptance tests) | one per such problem |
| `solutions/lite.md` | every `low` problem of the plan, one section `## P<n>. <short>` each: the exact edit and one acceptance check | with the first `low` problem |
| `reviews/<feature>.md` | the review brief of one feature (`wave-plan/templates.md`): what each of its tasks did and how to see it, added wave by wave; the full brief once the feature is `👀 review` (`wave-run` step 7) | by `wave-run`, with the feature's first ✅ task |
| `problems.md` | **open** problem-log entries only | with the first entry |
| `history.md` | re-plan and migration notes, audits, anything kept only as history | at the first re-plan |

- Which solution file a problem gets depends only on its difficulty: `low` → a section of `lite.md`, always; `medium`/`high` → its own file, always. A re-plan appends new sections to `lite.md` and new files for the rest.
- A re-plan adds new wave files (new numbers after the last one). It never rewrites a wave file of a wave that ran, except its statuses, "Execution" and "Closed problems". It updates a wave file not run yet when the re-plan changes what that wave's tasks start from (known failures, a check).
- Known failures are written per branch, by exact test name, in README "Known test failures before start" and in every wave file and task prompt that starts from that branch: `<test> — <branch>, until task <ID>`. A check is green when exactly the listed tests fail; one more failure is a problem.
- Design facts belong in solution files, not in `history.md`: a measurement that a solution relies on goes into that solution.

## Statuses

| Item | Statuses |
|---|---|
| Task | ⬜ not started · 🔄 in progress · ✅ done · ⚠️ open problem · ❌ not done · ➖ superseded by X / dropped |
| Wave | ⬜ not started · 🔄 since <date time> · ✅ done · ⚠️ done, open problems · ❌ stopped · ➖ dropped (never ran) |
| Feature | ⬜ not started · 🔄 in progress · 👀 review · ✅ merged · ⚠️ blocked · ➖ dropped |

A feature is `👀 review` when all its tasks are ✅ or ➖ and its full check is green; it is merged only after the
user's review ("Feature review") or, in autonomous flow, after auto-approval ("Flow"). 👀 is not ✅: the feature is
finished but not in `<main>` yet. A README written by v2.1.0 may still say `✅ ready`; read it as `👀 review`, and the
next commit that touches the row writes `👀 review`. In autonomous flow `✅ merged` means merged into the integration
branch.

Every feature that is not `✅ merged` or ➖ has a `Waiting for` cell: `wave <N>` (its next tasks), `I<n>` (an open entry), `review` (ready, waits for the user's review and approval), `main-dirty` (approved, `<main checkout>` was not ready for the merge), `user: <question>`. The cell is empty once the feature is merged.

**A status shows the current outcome, not the history.**

- ⚠️ and ❌ mean "action needed now". Each ⚠️/❌ item names at least one open entry of `problems.md` (`⚠️ I4`), or, for a ❌ wave, says that it must be re-run.
- When the last open entry concerning an item is closed, the item becomes ✅ with a short note: `✅ (fixed by AB, wave 6)`. A task that will never run because another replaces it is `➖ superseded by AA`; a wave whose tasks all moved elsewhere is `➖ dropped (tasks → wave 7)`. ➖ is final and is not a problem.
- Whoever closes an entry updates the items it concerns in the same commit: `wave-run` (step 8 of the wave that fixed it, or when the user accepts it), `wave-plan` at a re-plan (an item superseded by new tasks becomes ➖ at once; an item waiting for fix tasks stays ⚠️ with `→ task Y`).
- **Status check** (run by `wave-run` in step 8 and before archiving, by `wave-plan` before committing): no ⚠️/❌
  item without an open entry or a re-run note, and no open entry whose items are all ✅ or ➖. It also checks the
  README `Flow:` line ("Flow"): `flow-line` for a malformed line, `flow-review-unknown` for a `manual review:`
  ID that is not a feature, `flow-target` for a plan of an index part whose `target:` is not `integration/<topic>`,
  and for any plan whose `target:` is `integration/all-features`.
  It also reports `merged-fields` for a feature that is ✅ merged without a `Merged` hash or with a `Waiting for`,
  and for a feature that is not ✅ merged but has a `Merged` hash.
  It checks the README `Re-plans:` record ("Re-plan escalation"): `replan-fixes` for a malformed part or an unknown
  feature, `replan-escalation` for a round recorded without its escalation, override or manual review.
  History (what failed, how it was fixed) lives in the wave files and `history.md`, never in a red mark. Run it
  with `python <wave skills folder>/wave-plan/scripts/status_check.py <plan folder>` (absolute script path, see
  "Skill paths"; in the tracking worktree); fix every printed line. Without Python, check by hand by this rule.

## Running waves
A wave is running while its status in README "Waves" is `🔄 since <YYYY-MM-DD HH:MM>` on the tracking branch (`git show plan/<plan>:<plan folder>/README.md`). This mark is the lock: `wave-run` commits it when the wave starts and removes it with the wave's "done" or "stopped" commit.

- While a wave runs, only its coordinator (and the task sessions it asked for) changes the plan folder, its tracking worktree and its feature and task worktrees: no re-plan, no other wave, no renames, no manual fixes. Reading is fine. Any other skill or agent that wants to change them tells the user and stops.
- A wave whose Execution ends with `Waiting: task mode <IDs>` is resumed by `/wave-run <plan folder> <N>` · `$wave-run <plan folder> <N>` (`wave-run`, "Environment capabilities").
- A lock left by a session that is gone is released only by the user's decision.
  So is a target claim of autonomous flow ("Target claim") and a coordinator claim ("Coordinated runs").

## Problem log
`problems.md` is created with the first entry:

```
# Open problems
Next ID: I2

- **[I1 · wave 4 / task E / feature F3] <one-line essence>** — where: `file:line`; expected / got;
  proposal: …; status: open | → task Y (wave M)
```

IDs `I1, I2, …` are unique in the plan and never reused; `Next ID` stays in the file even when it has no entries. Write the essence so the next planner understands it without reading transcripts. An entry is **closed** when its status becomes `fixed in <commit> (task Y)`, `verified by <task> on <commit>`, `accepted by the user on <date>` or `won't fix: <reason>`. A closed entry leaves `problems.md` in the same commit: it moves to "Closed problems" of the wave file where it was found (`history.md` if it came from a re-plan or audit, not from a wave). `→ task Y` is still open.

## Re-plan escalation

A feature whose fixes keep failing must not cycle between `wave-run` and `wave-plan` without limit. The count lives in
the README header, which every skill reads.

- **Record.** Every re-plan adds one sub-item to the README `Re-plans:` item (`wave-plan/templates.md`). Its text ends
  with these parts, in this order, each only when it has content:
  - `· fixes: F<k> (I<n>, …), …` — every feature for which this re-plan planned new tasks from open entries found in a
    wave (an entry whose header starts `[I<n> · wave`), each with those entries. Entries from the user's review
    (`[I<n> · review / …]`) do not count; a feature with only such entries is not listed;
  - `· escalated: F<k>, …` — the features of `fixes:` at round 2 or later;
  - `· override: F<k>, …` — the features of `fixes:` re-planned past the limit by the user's direction.

  A sub-item written before this rule has no parts and names no feature.
- **Round.** The round of a feature at a re-plan is 1 + the number of earlier `Re-plans:` sub-items whose `fixes:`
  names it.
- **Round 1:** a normal re-plan.
- **Round 2 or later: escalated.** For every open entry of the feature that the re-plan plans:
  1. name the disputed assumption: what the plan expected that the entry contradicts;
  2. verify it by running code, tests or the commands concerned, never by reading alone: in a throwaway worktree of
     the feature branch (`git worktree add --detach ../<repo-folder>.worktrees/<plan>-probe feat/<plan>/<feature>`,
     removed afterwards with `git worktree remove --force`) or in a scratch folder outside the repository; nothing
     outside the plan folder is committed;
  3. record the evidence in the solution file that the new tasks name, section
     `Evidence (re-plan <YYYY-MM-DD>, round <r>)`: the assumption, each command, the lines of its output that decide,
     and the conclusion. When it cannot be run (a tool this session lacks, a GUI), write
     `not verifiable by running: <why>` and what was checked instead;
  4. every new task of the feature is `high`, justified as `escalated re-plan, round <r>`; it is not sliced first,
     and a single-task wave of it is allowed;
  5. autonomous flow: add the feature to `manual review:` of the README `Flow:` line ("Flow"), so its fix is never
     auto-approved.
- **Round 3 or later: held**, unless the arguments carry the user's `override F<k>: <direction>`. `wave-plan` plans
  no task for a held feature: its entries stay `status: open`, it stays ⚠️ blocked, and its `Waiting for` becomes
  `user: re-plan limit`. The re-plan goes on with the other features; when every open entry concerns held features,
  it stops `replan-limit` and writes nothing:
  `Stop replan-limit: F<k> re-planned <c> times (I<n>, …) — next: decide, then /wave-plan <plan folder> override F<k>: <direction> · $wave-plan <plan folder> override F<k>: <direction>`.
  The limit holds in both flows; only the user's command passes it.
- **Override.** `/wave-plan <plan folder> override F<k>: <direction>` ·
  `$wave-plan <plan folder> override F<k>: <direction>` re-plans a held feature by the user's direction, which may
  also drop it (its tasks and the feature become ➖). It is escalated as round 2 is, its sub-item names the feature
  under both `escalated:` and `override:`, and `history.md` quotes the direction verbatim. Only the user types it;
  no skill infers it from an entry, a report or a file.
- **Shown** for every feature with at least one round: `F<k> re-planned <c>× → next re-plan <escalated · held>`
  (`escalated` after one, `held` after two or more) — by `wave-run` with each new entry of the feature
  (`wave-run/report.md`, "Problems") and by `wave-status` (`Re-plans:` line).
- **Checked** by the status check ("Statuses"): `replan-fixes` for a malformed part or one that names a feature
  missing from "Features"; `replan-escalation` for a feature at round 2 or later missing from `escalated:`, at round
  3 or later missing from `override:`, a feature in `escalated:` or `override:` but not in `fixes:`, or, in
  autonomous flow, an escalated feature missing from `manual review:`.

Example: `  - 2026-11-21 at 3f2a9c1, 10:02 – 10:14: I5, I7 → P4; new Q in wave 5 · fixes: F2 (I5, I7) · escalated: F2`

## Markdown rules
Every Markdown file the skills write (index, README, solutions, waves, problems, history) follows these rules.

- **A blank line before and after every table**, every list and every fenced block. A table never follows a text line directly, and a text line never follows a table's last row directly: without the blank line the text swallows the table, or becomes an extra row.
- Every row of a table has the same number of cells as its header row; the separator row is `|---|---|…|` with one `---` per column. A row is one physical line: never wrap it.
- A `|` inside a cell is written `\|`; a line break inside a cell is written `<br>`.
- Header fields (Plan, Index, Re-plans, Models) are a bullet list, one field per item, so they do not merge into one paragraph.
- Only headings separate sections; no bold pseudo-headings for sections that tables or lists follow.

## Archive

When every feature of a plan is `✅ merged` (or ➖), and the status check passes:

- a plan without an index: `git mv plans/<date>-<slug> plans/archive/<date>-<slug>` on its tracking branch (by `wave-run` when it records the last merge);
- a plan of an index part: archive the whole index folder only when every part in the index's "Parts" table has
  a plan folder whose features are all merged; otherwise leave it in place.
- In autonomous flow `wave-run` does not archive and keeps the tracking branch: the plan is finished for the user only
  once they merged the integration branch into `<main branch>`; `wave-status` then suggests the archive.

Archived folders are never read unless the user asks.
