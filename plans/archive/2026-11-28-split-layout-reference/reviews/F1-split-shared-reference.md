# F1 · A Codex session can read the whole shared reference

- Branch: `feat/split-layout-reference/F1-split-shared-reference` · worktree: `D:\Documents\orbits\wave-method.worktrees\split-layout-reference-F1`
- 👀 review since 2026-11-28 18:24

## Essence

The shared reference `wave-plan/layout.md` was one 69 KB file that a Codex session never received whole. It is now seven
files of at most 16000 bytes, and the skills ask to read each in a tool call of its own; Codex follows that mostly, not
always.

## How to test

1. Open `docs/rehearsals/codex-split-layout.md`, section "Run 2: one file per tool call, steps 10" -> "Results": E3 (the
   fixture's feature merged) is met; E1, E2 and E4 (files received whole, one per call) are not.
2. Open `skills/wave-plan/layout.md`, table "Files of this reference", and look up a section, for example "Tier gate" ->
   it is in the file the table names.
3. Open `README.md`, the Codex section -> the "Permissions in Codex" reference names `layout-codex.md`.
4. Open a wave `SKILL.md`, section "Layout" -> it asks to read each reference file in a tool call of its own that prints
   that file and nothing else.

## Worth a look

- Accepted by the user (I3): a Codex session can still print several files in one call and not read what was cut; in
  run 2 one session did not receive most of "Integration target" and then merged the fixture's feature.
- Accepted by the user (I12-I18): other reading deviations of run 2, a sentence of the coordinator before `Started:`,
  small wording and line width differences, and what one run did not cover.
- Accepted earlier (I2): the release workflow now runs the layout test and has not run with it yet.

## Tasks

- A (wave 1) — the shared reference is seven files of at most 16000 bytes each; `layout.md` says which file holds which
  section and who reads it; the rules moved word for word.
- B (wave 1) — `test_layout.py` keeps the file sizes, the section table, the references to sections and the README
  anchors right; it runs in the release workflow and is listed in `CONTRIBUTING.md`.
- C (wave 1) — the skills and the README say to read the reference files whole and point at the right file.
- D (wave 1) — the record of the first Codex rehearsal of the split reference.
- E (wave 2) — each skill file is read in a tool call of its own; a task-mode session is told which reference files to
  read; `wave-status` always reads `layout-integration.md`.
- F (wave 2) — the record of the second rehearsal: the fixture's feature reached its merge; reading is still not always
  one file per call.

## Check

`python skills/wave-plan/scripts/test_status_check.py && python skills/wave-plan/scripts/test_layout.py && git diff --check main`
→ 43 checker tests and 7 layout tests OK, no whitespace errors; tests added: `skills/wave-plan/scripts/test_layout.py`
