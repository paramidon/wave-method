# One branch gathers all autonomous work

- Plan: `plans/2026-11-28-codex-perms-one-target/plan-2/` · slug: `codex-perms-one-target-p2` · tracking branch: `plan/codex-perms-one-target-p2` · created 2026-11-28 · base: 47d9e80 · planned 2026-11-28 18:44 – 2026-11-28 18:54
- Index: `plans/2026-11-28-codex-perms-one-target/index.md` part 2
- Re-plans:
  - 2026-11-28 at 1cd947d, 22:37 – 23:03: I2 → P3; I3 → P4; I4 → P5; I5 → P6; I6, I7 → P7; new H, I, J, K in wave 3 · fixes: F1 (I2, I3, I4, I5, I6, I7)

## Features
A feature reaches the main branch only as a whole, when all its tasks are ✅ or ➖ and the user approved it after review.

| ID | Slug | Title | P | Tasks (wave) | Done when | Status | Waiting for | Branch | Merged |
|---|---|---|---|---|---|---|---|---|---|
| F1 | `all-features-branch` | One branch gathers all autonomous work | P2, P3, P4, P5, P6, P7 | A (1), B (1), C (2), D (2), E (2), F (2), G (2), H (3), I (3), J (3), K (3) | acceptance tests 1–6 of `solutions/P2-all-features-branch.md` hold by the rehearsal record `docs/rehearsals/all-features.md`; tests 7 and 8 green; every skill edit of the solution's "Algorithm" is in place; examples' status checks print nothing; `git diff --check main` clean; acceptance tests 7 and 8 of `solutions/P3-new-branch-conflict.md` and the check of P5 hold by the same record (scenarios 7–9); the checks of `solutions/lite.md` P4, P6, P7 hold | ⚠️ blocked I2, I3, I4, I5, I6, I7 → wave 3 | wave 3 | `feat/codex-perms-one-target-p2/F1-all-features-branch` | |

Merged: short hash of the merge commit into the main branch.

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, B | ✅ |
| 2 | `waves/w02.md` | C, D, E, F, G | ⚠️ I2, I3, I4, I5, I6, I7 → wave 3 |
| 3 | `waves/w03.md` | H, I, J, K (after H) | 🔄 since 2026-11-29 00:34 |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `all-features-layout` | F1 | 1 | medium | ✅ |
| B | `reserved-target-check` | F1 | 1 | low | ✅ |
| C | `wave-run-syncs` | F1 | 2 | medium | ⚠️ I2, I3, I4 → H |
| D | `plan-triage-sync` | F1 | 2 | medium | ✅ |
| E | `status-shows-all-features` | F1 | 2 | medium | ⚠️ I5 → I |
| F | `all-features-docs` | F1 | 2 | medium | ⚠️ I6, I7 → J |
| G | `all-features-rehearsal` | F1 | 2 | medium | ✅ |
| H | `stop-on-gathered-conflict` | F1 | 3 | medium | 🔄 |
| I | `status-claim-command` | F1 | 3 | low | 🔄 |
| J | `auto-approval-readme` | F1 | 3 | low | 🔄 |
| K | `gathered-conflict-rehearsal` | F1 | 3 | medium | 🔄 |

Files, prompts and dependencies are in the wave files. Branch names, statuses and their rules:
`wave-plan/layout.md` of the wave skills. Marks are committed on the tracking branch `plan/codex-perms-one-target-p2`
and reach the main branch with each feature merge.

## User problems

- P2 — one extra branch, `integration/all-features`, collects every autonomously merged feature of the repository
  (the existing `integration/<topic>` branches included); the user tests it and merges it into `main` themself, and
  new lists are planned against it → F1 · `solutions/P2-all-features-branch.md`
- P3 — when `main` conflicts with the gathered work, creating an integration branch leaves a half-made branch behind
  and does not say where to resolve (I2) → F1 · `solutions/P3-new-branch-conflict.md`
- P4 — the report of a stop omits the `All features:` lines (I3) → F1 · `solutions/lite.md` (low)
- P5 — the merge-record check can read `integration/all-features` before it is synced (I4) → F1 · `solutions/lite.md`
  (low)
- P6 — `wave-status` shows a left-over all-features claim without its command (I5) → F1 · `solutions/lite.md` (low)
- P7 — the README splits the auto-approval list from its section, counts five conditions and still points to one
  integration branch (I6, I7) → F1 · `solutions/lite.md` (low)

## How to try

- F1 — in a repository that already has an `integration/<topic>` branch with commits not in `main` (the game
  repository has `integration/burger-truck-prologue`), install the F1 branch's skills (`install.ps1 -Target
  <repository>`) and run `/wave-status` → a block `## integration/all-features` says `not created yet` and lists that
  branch under `Not gathered`; then run any autonomous step that writes (the next wave of that index, or
  `/wave-auto <a small list>`) → its report has an `All features: integration/all-features <hash> — brought in
  integration/<topic>` line, `git log -1 --format=%s integration/all-features` reads `All features: bring in
  integration/<topic>`, `/wave-status` shows `Not gathered: none`, and a new index's `integration/<new topic>`
  contains the older index's work; before: nothing gathered the integration branches, and a new list was planned
  against `main` only. Then, in a scratch repository with an integration branch whose change `main` also made
  differently, start a new autonomous plan → `Stop target-conflict` naming the file and the `integration-all-features`
  worktree, and `git branch` lists no new integration branch; before: the new branch stayed and the stop did not say
  where to resolve

## Known test failures before start

- none: `test_status_check.py` 43 tests OK, `test_layout.py` 7 tests OK, examples' status checks print nothing, on
  `main` at 47d9e80; 46 and 7 tests OK, the same status checks and `git diff --check main` clean on the feature branch
  at 1cd947d

## Assumptions

- The branch is `integration/all-features` (the index's assumption; the user said "all_features как-нибудь"), and
  `all-features` is reserved: never an index topic, a plan slug or a plan's target.
- It is synced at the end of every autonomous run that writes an integration worktree (`wave-run` wave and merge
  form, `wave-plan`), right before a missing integration branch is created, and by an autonomous `wave-triage` before
  it reads code; not after each feature merge and not by a separate command.
- New integration branches start from it; existing ones are not refreshed from it (they keep receiving only `main`),
  so the existing flow stays as it is; two indexes meet only in `integration/all-features`.
- A sync itself never stops a run: a held claim, the branch checked out elsewhere or a conflict is one `All features:`
  line in the report and a `Not gathered` line in `/wave-status`; the user resolves a conflict by hand.
- Decided by the user on 2026-11-28 (re-plan): when `main` conflicts with the gathered work, a run that would create a
  new integration branch stops `target-conflict` and leaves no branch behind; it does not go on from `main`.
- Every `integration/*` branch is gathered, also an old one (the game repository's `integration/burger-truck-prologue`
  on its first autonomous run, no manual step); a branch is kept out by renaming it outside `integration/`.
- The rehearsal runs the documented git commands in a scratch repository; no skill is run end to end on a real
  project in this plan (the "How to try" line does that).
