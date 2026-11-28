# History

## Re-plan of 2026-11-28 (I2–I7)

- Round 1 for F1: a normal re-plan. All six entries come from wave 2.
- I2 was reproduced again in a scratch repository, with both ways of removing the new branch
  (`solutions/P3-new-branch-conflict.md`). I4, until then from reading only, was reproduced too (`solutions/lite.md`,
  P5).
- I2 had two possible fixes that behave differently; the user chose to stop the run and leave no branch behind, not to
  go on from `main` without the gathered work.
- I6: instead of the proposed `### Auto-approval` heading, the new subsection moves below the auto-approval text, which
  then reads as it does on `main`.
- Checks run on the feature branch at 1cd947d: `test_status_check.py` 46 tests OK, `test_layout.py` 7 tests OK,
  examples' status checks print nothing, `git diff --check main` clean.
- `main` was not merged into the tracking branch (its only commit beyond it is the merge of this plan, with no content
  the branch lacks), and the tracking branch was not merged into `main`: the session that asked for this re-plan said
  not to merge anything.
- Planned by `claude-sonnet-5-5`, below the high tier the planning skill recommends.
