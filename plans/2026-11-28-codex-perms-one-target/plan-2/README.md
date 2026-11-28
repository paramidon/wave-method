# One branch gathers all autonomous work

- Plan: `plans/2026-11-28-codex-perms-one-target/plan-2/` · slug: `codex-perms-one-target-p2` · tracking branch: `plan/codex-perms-one-target-p2` · created 2026-11-28 · base: 47d9e80 · planned 2026-11-28 18:44 – 2026-11-28 18:54
- Index: `plans/2026-11-28-codex-perms-one-target/index.md` part 2
- Re-plans: none

## Features
A feature reaches the main branch only as a whole, when all its tasks are ✅ or ➖ and the user approved it after review.

| ID | Slug | Title | P | Tasks (wave) | Done when | Status | Waiting for | Branch | Merged |
|---|---|---|---|---|---|---|---|---|---|
| F1 | `all-features-branch` | One branch gathers all autonomous work | P2 | A (1), B (1), C (2), D (2), E (2), F (2), G (2) | acceptance tests 1–6 of `solutions/P2-all-features-branch.md` hold by the rehearsal record `docs/rehearsals/all-features.md`; tests 7 and 8 green; every skill edit of the solution's "Algorithm" is in place; examples' status checks print nothing; `git diff --check main` clean | ⚠️ blocked I2, I3, I4, I5, I6, I7 | I2, I3, I4, I5, I6, I7 | `feat/codex-perms-one-target-p2/F1-all-features-branch` | |

Merged: short hash of the merge commit into the main branch.

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, B | ✅ |
| 2 | `waves/w02.md` | C, D, E, F, G | ⚠️ I2, I3, I4, I5, I6, I7 |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `all-features-layout` | F1 | 1 | medium | ✅ |
| B | `reserved-target-check` | F1 | 1 | low | ✅ |
| C | `wave-run-syncs` | F1 | 2 | medium | ⚠️ I2, I3, I4 |
| D | `plan-triage-sync` | F1 | 2 | medium | ✅ |
| E | `status-shows-all-features` | F1 | 2 | medium | ⚠️ I5 |
| F | `all-features-docs` | F1 | 2 | medium | ⚠️ I6, I7 |
| G | `all-features-rehearsal` | F1 | 2 | medium | ✅ |

Files, prompts and dependencies are in the wave files. Branch names, statuses and their rules:
`wave-plan/layout.md` of the wave skills. Marks are committed on the tracking branch `plan/codex-perms-one-target-p2`
and reach the main branch with each feature merge.

## User problems

- P2 — one extra branch, `integration/all-features`, collects every autonomously merged feature of the repository
  (the existing `integration/<topic>` branches included); the user tests it and merges it into `main` themself, and
  new lists are planned against it → F1 · `solutions/P2-all-features-branch.md`

## How to try

- F1 — in a repository that already has an `integration/<topic>` branch with commits not in `main` (the game
  repository has `integration/burger-truck-prologue`), install the F1 branch's skills (`install.ps1 -Target
  <repository>`) and run `/wave-status` → a block `## integration/all-features` says `not created yet` and lists that
  branch under `Not gathered`; then run any autonomous step that writes (the next wave of that index, or
  `/wave-auto <a small list>`) → its report has an `All features: integration/all-features <hash> — brought in
  integration/<topic>` line, `git log -1 --format=%s integration/all-features` reads `All features: bring in
  integration/<topic>`, `/wave-status` shows `Not gathered: none`, and a new index's `integration/<new topic>`
  contains the older index's work; before: nothing gathered the integration branches, and a new list was planned
  against `main` only

## Known test failures before start

- none: `test_status_check.py` 43 tests OK, `test_layout.py` 7 tests OK, examples' status checks print nothing, on
  `main` at 47d9e80

## Assumptions

- The branch is `integration/all-features` (the index's assumption; the user said "all_features как-нибудь"), and
  `all-features` is reserved: never an index topic, a plan slug or a plan's target.
- It is synced at the end of every autonomous run that writes an integration worktree (`wave-run` wave and merge
  form, `wave-plan`), right before a missing integration branch is created, and by an autonomous `wave-triage` before
  it reads code; not after each feature merge and not by a separate command.
- New integration branches start from it; existing ones are not refreshed from it (they keep receiving only `main`),
  so the existing flow stays as it is; two indexes meet only in `integration/all-features`.
- A sync never stops a run: a held claim, the branch checked out elsewhere or a conflict is one `All features:` line in
  the report and a `Not gathered` line in `/wave-status`; the user resolves a conflict by hand.
- Every `integration/*` branch is gathered, also an old one (the game repository's `integration/burger-truck-prologue`
  on its first autonomous run, no manual step); a branch is kept out by renaming it outside `integration/`.
- The rehearsal runs the documented git commands in a scratch repository; no skill is run end to end on a real
  project in this plan (the "How to try" line does that).
