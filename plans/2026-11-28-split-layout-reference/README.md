# A Codex session can read the whole shared reference

- Plan: `plans/2026-11-28-split-layout-reference/` · slug: `split-layout-reference` · tracking branch: `plan/split-layout-reference` · created 2026-11-28 · base: f2a507b · planned 2026-11-28 04:21 – 2026-11-28 04:26
- Re-plans: none

## Features
A feature reaches the main branch only as a whole, when all its tasks are ✅ or ➖ and the user approved it after review.

| ID | Slug | Title | P | Tasks (wave) | Done when | Status | Waiting for | Branch | Merged |
|---|---|---|---|---|---|---|---|---|---|
| F1 | `split-shared-reference` | A Codex session can read the whole shared reference | P1 | A (1), B (1), C (1), D (1) | acceptance tests of `solutions/P1-split-layout.md` hold, 7 by the rehearsal record; checker tests and `test_layout.py` OK; `git diff --check main` clean | ⚠️ blocked I1, I2, I3, I4, I5, I6, I7, I8, I9, I10, I11 | I1, I2, I3, I4, I5, I6, I7, I8, I9, I10, I11 | `feat/split-layout-reference/F1-split-shared-reference` | |

Merged: short hash of the merge commit into the main branch.

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, B (after A), C, D (after A, B, C) | ⚠️ I1, I2, I3, I4, I5, I6, I7, I8, I9, I10, I11 |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `split-reference-files` | F1 | 1 | medium | ✅ |
| B | `reference-layout-test` | F1 | 1 | medium | ⚠️ I1, I2 |
| C | `skills-read-whole` | F1 | 1 | low | ✅ |
| D | `split-layout-rehearsal` | F1 | 1 | medium | ⚠️ I3, I4, I5, I6, I7, I8, I9, I10, I11 |

Files, prompts and dependencies are in the wave files. Branch names, statuses and their rules:
`wave-plan/layout.md` of the wave skills. Marks are committed on the tracking branch `plan/split-layout-reference` and
reach the main branch with each feature merge.

Order between plans: wave 1 starts only after the features of `plans/2026-11-28-task-subject-slug/` and then of
`plans/2026-11-28-task-mode-commit-rules/` are in `main` (`waves/w01.md`, "Depends on").

## User problems

- P1 — a Codex session never receives all of the 69 KB shared reference `wave-plan/layout.md`, so it can miss rules it
  has to follow; the user chose to split it → F1 · `solutions/P1-split-layout.md`

## How to try

- F1 — open `docs/rehearsals/codex-split-layout.md` on the feature branch → its results table says whether every Codex
  session of the run received every line of the files its role requires; before: no session received all of
  `layout.md`

## Known test failures before start

- none — `python skills/wave-plan/scripts/test_status_check.py` → 43 tests OK on `main` at f2a507b;
  `status_check.py` on every `examples/*/` → no output; `git diff --check` → no output

## Assumptions

- "Split" means: the text moves word for word into seven files of at most 16000 bytes; no rule is reworded. Existing
  references `layout.md`, "<section>" stay and are resolved by a table in `layout.md`.
- The five `SKILL.md` files get a sentence on how to read the reference; they are not split themselves, although four of
  them are over 16000 bytes (solution, "Limits").
- The feature includes one Codex rehearsal (task D, uses the account's quota): without it nothing shows that the
  sessions now receive the files.
- The canonical skill text is under `skills/`; `.claude/skills/` and `.agents/skills/` are installed copies and are not
  edited.
