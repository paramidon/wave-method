# Lite solutions (low problems)

## P4. The report of a stop omits the `All features:` lines

User problem: a sync that ran before a stop is not reported (I3) · feature F1

**Edit:** `skills/wave-run/report.md`, "Stop before the wave started": the report also holds the `All features:` lines
when a sync ran, and "Nothing was changed except" also names what a sync gathered into `integration/all-features`;
`skills/wave-run/SKILL.md`, "Stops": a sync before such a stop stays; `skills/wave-plan/SKILL.md`, the autonomous
paragraph of the answer: each `All features:` line is printed in the answer of a stop too. · **Check:**
`git grep -n "All features:" -- skills/wave-run/report.md` shows a line in "Stop before the wave started".

## P5. The merge-record check can read `integration/all-features` before it is synced

User problem: with `integration/<name>` missing and `integration/all-features` behind `main`, a feature the user merged
into `main` is not recorded and the run can stop `feature-unmerged` wrongly (I4) · feature F1

**Edit:** `skills/wave-run/autonomous.md`, the merge-record paragraph of "Integration target": while
`integration/<name>` is missing, a feature branch counts as merged when it is merged into `<main branch>` or, when that
branch exists, into `integration/all-features`; its merge hash is read against `<main branch>` when it is merged there,
else against `integration/all-features`. · **Check** (record `docs/rehearsals/all-features.md`, scenario 9): a feature
branch merged into `main` while `integration/all-features` is behind →
`git branch --merged integration/all-features "feat/*"` does not list it, `git branch --merged main "feat/*"` does, and
`git log --merges --ancestry-path --format=%h <branch>..main` ends with the merge commit's hash.

Confirmed on 2026-11-28 in a scratch repository: exactly these outputs (the entry was from reading only).

## P6. `wave-status` has no place for the all-features claim command when there are no plans

User problem: a stale claim is shown without the command that removes it (I5) · feature F1

**Edit:** `skills/wave-status/SKILL.md`: the `Claimed by:` line of the `## integration/all-features` block carries the
command; the "Leftovers" bullet no longer lists that claim; the block is also printed when only the claim exists (a
sync that died before it made the branch). · **Check:**
`git grep -c "git update-ref -d refs/wave-method/claims/integration/all-features" -- skills/wave-status/SKILL.md`
prints 2 (the block's rule and the Template).

## P7. The README separates the auto-approval list from its section and still points to one integration branch

User problem: after "All features in one branch", the auto-approval list reads as part of it, it says five conditions
instead of six, and the introduction, glossary and safety rules still send the user to the per-index branch only
(I6, I7) · feature F1

**Edit:** `README.md`: move the subsection "All features in one branch" below the auto-approval text, so that text
stays under "The integration branch" (no new heading); six conditions, with the sixth in the list
(`skills/wave-plan/layout-flow.md`, "Auto-approval"); the introduction, the "How it works" table, the glossary, "In the
morning" and "Safety rules" name `integration/all-features`. · **Check:**
`git grep -n -E "five (auto-approval )?conditions" -- README.md` prints nothing, and in `README.md` the heading
`### All features in one branch` comes after the line "Auto-approval requires all six conditions."
