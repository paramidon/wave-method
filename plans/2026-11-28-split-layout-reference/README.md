# A Codex session can read the whole shared reference

- Plan: `plans/2026-11-28-split-layout-reference/` · slug: `split-layout-reference` · tracking branch: `plan/split-layout-reference` · created 2026-11-28 · base: f2a507b · planned 2026-11-28 04:21 – 2026-11-28 04:26
- Re-plans:
  - 2026-11-28 at 152f07b, 17:40 – 17:44: I1, I2, I4, I7, I9, I10, I11 accepted by the user; I3, I5, I6, I8 → P2; new E, F in wave 2 · fixes: F1 (I3, I5, I6, I8)

## Features
A feature reaches the main branch only as a whole, when all its tasks are ✅ or ➖ and the user approved it after review.

| ID | Slug | Title | P | Tasks (wave) | Done when | Status | Waiting for | Branch | Merged |
|---|---|---|---|---|---|---|---|---|---|
| F1 | `split-shared-reference` | A Codex session can read the whole shared reference | P1, P2 | A (1), B (1), C (1), D (1), E (2), F (2) | acceptance tests of `solutions/P1-split-layout.md` hold (test 4 as `solutions/P2-read-one-per-call.md` changes its words), 7 by the rehearsal record; acceptance tests of P2 hold, 5 by run 2 of the record; checker tests and `test_layout.py` OK; `git diff --check main` clean | ⚠️ blocked I3, I12, I13, I14, I15, I16, I17, I18 | I3 | `feat/split-layout-reference/F1-split-shared-reference` | |

Merged: short hash of the merge commit into the main branch.

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, B (after A), C, D (after A, B, C) | ⚠️ I3 |
| 2 | `waves/w02.md` | E, F (after E) | ⚠️ I3, I12, I13, I14, I15, I16, I17, I18 |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `split-reference-files` | F1 | 1 | medium | ✅ |
| B | `reference-layout-test` | F1 | 1 | medium | ✅ (I1, I2 accepted by the user) |
| C | `skills-read-whole` | F1 | 1 | low | ✅ |
| D | `split-layout-rehearsal` | F1 | 1 | medium | ⚠️ I3 |
| E | `read-one-per-call` | F1 | 2 | low | ⚠️ I3, I12, I13 |
| F | `split-layout-rehearsal-2` | F1 | 2 | medium | ⚠️ I14, I15, I16, I17, I18 |

Files, prompts and dependencies are in the wave files. Branch names, statuses and their rules:
`wave-plan/layout.md` of the wave skills. Marks are committed on the tracking branch `plan/split-layout-reference` and
reach the main branch with each feature merge.

Order between plans: wave 1 starts only after the features of `plans/2026-11-28-task-subject-slug/` and then of
`plans/2026-11-28-task-mode-commit-rules/` are in `main` (`waves/w01.md`, "Depends on").

## User problems

- P1 — a Codex session never receives all of the 69 KB shared reference `wave-plan/layout.md`, so it can miss rules it
  has to follow; the user chose to split it → F1 · `solutions/P1-split-layout.md`
- P2 — re-plan of I3, I5, I6, I8: the rehearsal's sessions still miss reference files (several files printed in one
  tool call; a task session and the status step skip a file they need), and the run ended before the merge → F1 ·
  `solutions/P2-read-one-per-call.md`

## How to try

- F1 — open `docs/rehearsals/codex-split-layout.md` on the feature branch, section "Run 2" → its results table says
  whether every Codex session received every line of the files its role requires, read each in a tool call of its own,
  and whether the fixture's feature was merged; before: no session received all of `layout.md`

## Known test failures before start

- none — `python skills/wave-plan/scripts/test_status_check.py` → 43 tests OK on `main` at f2a507b;
  `status_check.py` on every `examples/*/` → no output; `git diff --check` → no output
- none — `feat/split-layout-reference/F1-split-shared-reference` at 152f07b (wave 2 starts from it): 43 checker tests
  and 7 layout tests OK, `status_check.py` on every `examples/*/` → no output, `git diff --check main` → no output

## Assumptions

- "Split" means: the text moves word for word into seven files of at most 16000 bytes; no rule is reworded. Existing
  references `layout.md`, "<section>" stay and are resolved by a table in `layout.md`.
- The five `SKILL.md` files get a sentence on how to read the reference; they are not split themselves, although four of
  them are over 16000 bytes (solution, "Limits").
- The feature includes one Codex rehearsal (task D, uses the account's quota): without it nothing shows that the
  sessions now receive the files.
- Re-plan: the unit of a read is the tool call, not the shell command; `wave-status` reads `layout-integration.md`
  always, since it cannot know a plan's flow before reading it (`solutions/P2-read-one-per-call.md`, "Approach").
- The canonical skill text is under `skills/`; `.claude/skills/` and `.agents/skills/` are installed copies and are not
  edited.
