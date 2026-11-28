# History

## Re-plan 2026-11-28 (round 1 for F1)

- Input: the user accepted I1, I2, I4, I7, I9, I10 and I11 and asked to re-plan I3, I5, I6 and I8 in the same feature
  F1, with a larger step limit for the new Codex run (for example `steps 10`), so that it reaches the merge. Details of
  run 1: `docs/rehearsals/codex-split-layout.md` on the feature branch.
- Closed: I1, I2, I4, I7, I9, I10, I11 as `accepted by the user on 2026-11-28`, moved to "Closed problems" of
  `waves/w01.md`. Task B becomes ✅ (its entries I1, I2 are accepted).
- Verified on `feat/split-layout-reference/F1-split-shared-reference` at 152f07b: the reading phrase "with a command
  that reads that file alone" stands in `layout.md:21` and six places of five `SKILL.md` files; `task-mode.md:27-28`
  limits a task session to plan files and names no reference file; the `wave-status` row of "Who reads what" reads
  `layout-integration.md` only in autonomous flow. `layout.md` is 11626 bytes, `task-mode.md` 6990: room for the new
  texts under 16000.
- Solution: P2 (`solutions/P2-read-one-per-call.md`). Task E (low: verbatim texts) and task F (medium: run 2 of the
  rehearsal with `steps 10`, after E) in wave 2. I3, I5, I6 are `→ task E (wave 2), checked by task F`; I8 is
  `→ task F (wave 2)`. F1, task D and wave 1 stay ⚠️ I3, I5, I6, I8 until they close. Acceptance test 4 of P1 now
  checks the new words (note under it).
- Round: F1's first re-plan from wave entries, so no escalation; the sub-item carries `· fixes: F1 (I3, I5, I6, I8)`.
- Check on the feature branch before the re-plan: 43 checker tests and 7 layout tests OK, `status_check.py` on every
  `examples/*/` silent, `git diff --check main` clean.
