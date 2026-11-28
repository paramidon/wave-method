# Rehearsal: the all-features branch

2026-11-28 · `git version 2.52.0.windows.1` · skill texts at `2f83863`

## Setup

The commands below ran in Git Bash (bash 5.2.37) on Windows, in a new folder of the system temporary directory,
written as `<scratch>`. I ran the steps of "All-features sync" (`skills/wave-plan/layout-all-features.md`) by hand,
reading each output before the next command; no script wraps a step. Exit codes were printed with `echo "exit=$?"`
after a command; those `echo` lines are left out of the command blocks. Shell variables do not survive from one call
to the next, so each release names its claim oid literally. The scratch folder was removed at the end.

Step 2 of the sync names no command for "the worktree exists", "is a worktree of this repository" and "is on `<af>`";
I used `ls -d`, `git worktree list --porcelain` and `git rev-parse --abbrev-ref HEAD`.

```bash
cd "<scratch>"
git init -b main repo
cd repo
git config user.name "Wave rehearsal"
git config user.email "wave-rehearsal@example.invalid"
git config core.autocrlf false
printf 'greeting: hello\ncolour: blue\n' > a.txt
git add a.txt
git commit -m init
git worktree add -b integration/alpha ../repo.worktrees/integration-alpha main
printf 'greeting: hello from alpha\ncolour: blue\n' > ../repo.worktrees/integration-alpha/a.txt
git -C ../repo.worktrees/integration-alpha add a.txt
git -C ../repo.worktrees/integration-alpha commit -m "alpha: greet from alpha"
```

`integration/alpha` stands for the integration branch of an index made before the rule. All later commands run in
`<scratch>/repo`, which stays the main checkout.

## Scenario 1. Migration

- **Run** — the first sync, with `main` and `integration/alpha` only.
- **Expected** — The all-features branch and its worktree are created; `git log -1 --format=%s integration/all-features` is `All features: bring in integration/alpha`; `integration/alpha` is an ancestor of it; the claim ref is gone; the line says `brought in integration/alpha`.
- **Seen** — Step 2 found no checkout and no worktree folder, step 3 created both from `main`, `main` was already an ancestor, and `integration/alpha` was merged without a conflict. Line: `All features: integration/all-features 0b653ed — brought in integration/alpha`.
- **Result** — pass.

```bash
git for-each-ref refs/heads refs/wave-method
# step 1
token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n'); now=$(date '+%Y-%m-%d %H:%M')
oid=$(printf '%s\n' "rehearsal sync $now run $token" | git hash-object -w --stdin)
git update-ref refs/wave-method/claims/integration/all-features "$oid" 0000000000000000000000000000000000000000
git for-each-ref refs/wave-method
git cat-file -p refs/wave-method/claims/integration/all-features
# step 2
git worktree list --porcelain | grep -B2 'branch refs/heads/integration/all-features'
ls -d ../repo.worktrees/integration-all-features
# step 3
git rev-parse -q --verify refs/heads/integration/all-features
git worktree add -b integration/all-features ../repo.worktrees/integration-all-features main
# step 4
git for-each-ref --format="%(refname:short)" --sort=refname refs/heads/integration/
git merge-base --is-ancestor main integration/all-features
git merge-base --is-ancestor integration/alpha integration/all-features
git -C ../repo.worktrees/integration-all-features merge --no-ff integration/alpha -m "All features: bring in integration/alpha"
# step 5
git update-ref -d refs/wave-method/claims/integration/all-features "bb5d208f1b48c249047dd3ad9c892ec371a1de02"
# step 6 and checks
git rev-parse --short integration/all-features
git log -1 --format=%s integration/all-features
git merge-base --is-ancestor integration/alpha integration/all-features
git -C ../repo.worktrees/integration-all-features status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features rev-parse -q --verify MERGE_HEAD
git for-each-ref refs/heads refs/wave-method
git rev-parse -q --verify refs/wave-method/claims/integration/all-features
```

```text
before:
8caa2dfd6f1fccacf25882ef42c5b1fd92594b6c commit refs/heads/integration/alpha
d14aac21e03a4101afdfceac43ddfd147cad683a commit refs/heads/main
claim (exit 0):
bb5d208f1b48c249047dd3ad9c892ec371a1de02 blob refs/wave-method/claims/integration/all-features
rehearsal sync 2026-11-28 21:02 run 6c31a2df
step 2: grep exit 1, ls exit 2
step 3: rev-parse exit 1, worktree add exit 0
step 4 sources: integration/all-features, integration/alpha
  main is-ancestor exit 0; integration/alpha is-ancestor exit 1; merge exit 0
release exit 0; short head 0b653ed
log -1: All features: bring in integration/alpha
is-ancestor integration/alpha: exit 0
status --porcelain --untracked-files=no: no output
rev-parse -q --verify MERGE_HEAD: exit 1
after:
0b653edce4134b1f31ec893b95eeab5e85527b11 commit refs/heads/integration/all-features
8caa2dfd6f1fccacf25882ef42c5b1fd92594b6c commit refs/heads/integration/alpha
d14aac21e03a4101afdfceac43ddfd147cad683a commit refs/heads/main
claim ref: rev-parse exit 1
```

## Scenario 2. A new branch starts from it

- **Run** — create `integration/beta` as `wave-run` creates a missing integration branch: a sync first, then `git worktree add -b` from `integration/all-features`.
- **Expected** — The sync before the creation brings in nothing new, and alpha's change is in beta's worktree.
- **Seen** — Both sources were ancestors, so nothing was merged. Beta started at the all-features head and its `a.txt` has alpha's line. Line: `All features: integration/all-features 0b653ed — brought in nothing new`.
- **Result** — pass.

```bash
git for-each-ref refs/heads refs/wave-method
git rev-parse --short integration/all-features
# step 1
token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n'); now=$(date '+%Y-%m-%d %H:%M')
oid=$(printf '%s\n' "rehearsal sync $now run $token" | git hash-object -w --stdin)
git update-ref refs/wave-method/claims/integration/all-features "$oid" 0000000000000000000000000000000000000000
# step 2
git worktree list --porcelain | grep -B2 'branch refs/heads/integration/all-features'
git -C ../repo.worktrees/integration-all-features rev-parse --abbrev-ref HEAD
git -C ../repo.worktrees/integration-all-features status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features rev-parse -q --verify MERGE_HEAD
# step 4
git for-each-ref --format="%(refname:short)" --sort=refname refs/heads/integration/
git merge-base --is-ancestor main integration/all-features
git merge-base --is-ancestor integration/alpha integration/all-features
# step 5
git update-ref -d refs/wave-method/claims/integration/all-features "c3a2d4e91a839d76f4072a7cfafeae8eddeccae1"
git rev-parse --short integration/all-features
# the new integration branch
git worktree add -b integration/beta ../repo.worktrees/integration-beta integration/all-features
# checks
cat ../repo.worktrees/integration-beta/a.txt
git merge-base --is-ancestor integration/alpha integration/beta
git log -1 --format=%s integration/beta
git log -1 --format=%s integration/all-features
git -C ../repo.worktrees/integration-all-features status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features rev-parse -q --verify MERGE_HEAD
git for-each-ref refs/heads refs/wave-method
git rev-parse -q --verify refs/wave-method/claims/integration/all-features
```

```text
before (short head 0b653ed):
0b653edce4134b1f31ec893b95eeab5e85527b11 commit refs/heads/integration/all-features
8caa2dfd6f1fccacf25882ef42c5b1fd92594b6c commit refs/heads/integration/alpha
d14aac21e03a4101afdfceac43ddfd147cad683a commit refs/heads/main
claim exit 0: rehearsal sync 2026-11-28 21:02 run 95277cc5
step 2: branch at <scratch>/repo.worktrees/integration-all-features; on integration/all-features;
  status no output; MERGE_HEAD exit 1
step 4 sources: integration/all-features, integration/alpha
  main is-ancestor exit 0; integration/alpha is-ancestor exit 0
release exit 0; short head 0b653ed; worktree add exit 0
a.txt in beta's worktree:
  greeting: hello from alpha
  colour: blue
is-ancestor integration/alpha integration/beta: exit 0
log -1 of beta and of all-features: All features: bring in integration/alpha
status --porcelain --untracked-files=no: no output
rev-parse -q --verify MERGE_HEAD: exit 1
after:
0b653edce4134b1f31ec893b95eeab5e85527b11 commit refs/heads/integration/all-features
8caa2dfd6f1fccacf25882ef42c5b1fd92594b6c commit refs/heads/integration/alpha
0b653edce4134b1f31ec893b95eeab5e85527b11 commit refs/heads/integration/beta
d14aac21e03a4101afdfceac43ddfd147cad683a commit refs/heads/main
claim ref: rev-parse exit 1
```

## Scenario 3. Idempotent

- **Run** — one more sync with nothing new.
- **Expected** — No new commit (head unchanged); the line says `brought in nothing new`.
- **Seen** — All three sources were ancestors, no merge ran, and every ref is the same before and after. Line: `All features: integration/all-features 0b653ed — brought in nothing new`.
- **Result** — pass.

```bash
git for-each-ref refs/heads refs/wave-method
# step 1
token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n'); now=$(date '+%Y-%m-%d %H:%M')
oid=$(printf '%s\n' "rehearsal sync $now run $token" | git hash-object -w --stdin)
git update-ref refs/wave-method/claims/integration/all-features "$oid" 0000000000000000000000000000000000000000
# step 2
git worktree list --porcelain | grep -B2 'branch refs/heads/integration/all-features'
git -C ../repo.worktrees/integration-all-features rev-parse --abbrev-ref HEAD
git -C ../repo.worktrees/integration-all-features status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features rev-parse -q --verify MERGE_HEAD
# step 4
git for-each-ref --format="%(refname:short)" --sort=refname refs/heads/integration/
git merge-base --is-ancestor main integration/all-features
git merge-base --is-ancestor integration/alpha integration/all-features
git merge-base --is-ancestor integration/beta integration/all-features
# step 5
git update-ref -d refs/wave-method/claims/integration/all-features "23b7038028db2657d145ccb346556aed4ae9a9dc"
# step 6 and checks
git rev-parse --short integration/all-features
git log -1 --format=%s integration/all-features
git -C ../repo.worktrees/integration-all-features status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features rev-parse -q --verify MERGE_HEAD
git for-each-ref refs/heads refs/wave-method
git rev-parse -q --verify refs/wave-method/claims/integration/all-features
```

```text
before:
0b653edce4134b1f31ec893b95eeab5e85527b11 commit refs/heads/integration/all-features
8caa2dfd6f1fccacf25882ef42c5b1fd92594b6c commit refs/heads/integration/alpha
0b653edce4134b1f31ec893b95eeab5e85527b11 commit refs/heads/integration/beta
d14aac21e03a4101afdfceac43ddfd147cad683a commit refs/heads/main
claim exit 0: rehearsal sync 2026-11-28 21:02 run 89458595
step 2: branch at <scratch>/repo.worktrees/integration-all-features; on integration/all-features;
  status no output; MERGE_HEAD exit 1
step 4 sources: integration/all-features, integration/alpha, integration/beta
  is-ancestor exit 0 for main, integration/alpha and integration/beta
release exit 0; short head 0b653ed
log -1: All features: bring in integration/alpha
status --porcelain --untracked-files=no: no output
rev-parse -q --verify MERGE_HEAD: exit 1
after: the four refs as before; claim ref: rev-parse exit 1
```

## Scenario 4. Conflict

- **Run** — after scenarios 2 and 3, commit different changes of the same line of `a.txt` on alpha and on beta, sync, then sync again.
- **Expected** — Alpha is brought in and beta conflicts: `brought in integration/alpha · conflicts: integration/beta: <file>`. Afterwards the all-features worktree has no tracked change and no `MERGE_HEAD`. The next sync reports the same conflict again and brings in nothing new.
- **Seen** — First sync: `All features: integration/all-features 04158d2 — brought in integration/alpha · conflicts: integration/beta: a.txt`. Second sync: `All features: integration/all-features 04158d2 — brought in nothing new · conflicts: integration/beta: a.txt`. After both, the worktree was clean without a `MERGE_HEAD` and the claim ref was gone.
- **Result** — pass.

```bash
printf 'greeting: hello again from alpha\ncolour: blue\n' > ../repo.worktrees/integration-alpha/a.txt
git -C ../repo.worktrees/integration-alpha add a.txt
git -C ../repo.worktrees/integration-alpha commit -m "alpha: greet again"
printf 'greeting: hello from beta\ncolour: blue\n' > ../repo.worktrees/integration-beta/a.txt
git -C ../repo.worktrees/integration-beta add a.txt
git -C ../repo.worktrees/integration-beta commit -m "beta: greet from beta"
git for-each-ref refs/heads refs/wave-method
# first sync, step 1
token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n'); now=$(date '+%Y-%m-%d %H:%M')
oid=$(printf '%s\n' "rehearsal sync $now run $token" | git hash-object -w --stdin)
git update-ref refs/wave-method/claims/integration/all-features "$oid" 0000000000000000000000000000000000000000
# step 2
git worktree list --porcelain | grep -B2 'branch refs/heads/integration/all-features'
git -C ../repo.worktrees/integration-all-features rev-parse --abbrev-ref HEAD
git -C ../repo.worktrees/integration-all-features status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features rev-parse -q --verify MERGE_HEAD
# step 4
git for-each-ref --format="%(refname:short)" --sort=refname refs/heads/integration/
git merge-base --is-ancestor main integration/all-features
git merge-base --is-ancestor integration/alpha integration/all-features
git -C ../repo.worktrees/integration-all-features merge --no-ff integration/alpha -m "All features: bring in integration/alpha"
git merge-base --is-ancestor integration/beta integration/all-features
git -C ../repo.worktrees/integration-all-features merge --no-ff integration/beta -m "All features: bring in integration/beta"
git -C ../repo.worktrees/integration-all-features diff --name-only --diff-filter=U
git -C ../repo.worktrees/integration-all-features merge --abort
# step 5
git update-ref -d refs/wave-method/claims/integration/all-features "2fb885050d1bbead19342402067442967bcb133f"
# step 6 and checks
git rev-parse --short integration/all-features
git log -1 --format=%s integration/all-features
git merge-base --is-ancestor integration/alpha integration/all-features
git merge-base --is-ancestor integration/beta integration/all-features
git -C ../repo.worktrees/integration-all-features status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features rev-parse -q --verify MERGE_HEAD
git for-each-ref refs/heads refs/wave-method
git rev-parse -q --verify refs/wave-method/claims/integration/all-features
# second sync, step 1
token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n'); now=$(date '+%Y-%m-%d %H:%M')
oid=$(printf '%s\n' "rehearsal sync $now run $token" | git hash-object -w --stdin)
git update-ref refs/wave-method/claims/integration/all-features "$oid" 0000000000000000000000000000000000000000
# step 2
git worktree list --porcelain | grep -B2 'branch refs/heads/integration/all-features'
git -C ../repo.worktrees/integration-all-features rev-parse --abbrev-ref HEAD
git -C ../repo.worktrees/integration-all-features status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features rev-parse -q --verify MERGE_HEAD
# step 4
git for-each-ref --format="%(refname:short)" --sort=refname refs/heads/integration/
git merge-base --is-ancestor main integration/all-features
git merge-base --is-ancestor integration/alpha integration/all-features
git merge-base --is-ancestor integration/beta integration/all-features
git -C ../repo.worktrees/integration-all-features merge --no-ff integration/beta -m "All features: bring in integration/beta"
git -C ../repo.worktrees/integration-all-features diff --name-only --diff-filter=U
git -C ../repo.worktrees/integration-all-features merge --abort
# step 5
git update-ref -d refs/wave-method/claims/integration/all-features "7fd468d7972dbb073ea8e0f8f200763cd556dcde"
# step 6 and checks
git rev-parse --short integration/all-features
git log -1 --format=%s integration/all-features
git -C ../repo.worktrees/integration-all-features status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features rev-parse -q --verify MERGE_HEAD
git for-each-ref refs/heads refs/wave-method
git rev-parse -q --verify refs/wave-method/claims/integration/all-features
```

```text
before:
0b653edce4134b1f31ec893b95eeab5e85527b11 commit refs/heads/integration/all-features
976ca862f650e1d35188d36af01404bb2288fea3 commit refs/heads/integration/alpha
2b2fdb56f17af9c7c3eda820f4c74b9105975664 commit refs/heads/integration/beta
d14aac21e03a4101afdfceac43ddfd147cad683a commit refs/heads/main
first sync
claim exit 0: rehearsal sync 2026-11-28 21:03 run 4036b2d7
step 2: on integration/all-features; status no output; MERGE_HEAD exit 1
step 4 sources: integration/all-features, integration/alpha, integration/beta
  main is-ancestor exit 0
  integration/alpha is-ancestor exit 1; merge exit 0
  integration/beta is-ancestor exit 1; merge exit 1:
    CONFLICT (content): Merge conflict in a.txt
  diff --name-only --diff-filter=U: a.txt
  merge --abort exit 0
release exit 0; short head 04158d2
log -1: All features: bring in integration/alpha
is-ancestor: integration/alpha exit 0, integration/beta exit 1
status --porcelain --untracked-files=no: no output
rev-parse -q --verify MERGE_HEAD: exit 1
after:
04158d2abe43bd612cd37b3d30d4ccbff82b2701 commit refs/heads/integration/all-features
976ca862f650e1d35188d36af01404bb2288fea3 commit refs/heads/integration/alpha
2b2fdb56f17af9c7c3eda820f4c74b9105975664 commit refs/heads/integration/beta
d14aac21e03a4101afdfceac43ddfd147cad683a commit refs/heads/main
claim ref: rev-parse exit 1
second sync
claim exit 0: rehearsal sync 2026-11-28 21:03 run 0aebacee
step 2: on integration/all-features; status no output; MERGE_HEAD exit 1
step 4: main and integration/alpha is-ancestor exit 0; integration/beta exit 1; merge exit 1:
    CONFLICT (content): Merge conflict in a.txt
  diff --name-only --diff-filter=U: a.txt
  merge --abort exit 0
release exit 0; short head 04158d2
log -1: All features: bring in integration/alpha
status --porcelain --untracked-files=no: no output
rev-parse -q --verify MERGE_HEAD: exit 1
after: the four refs as after the first sync; claim ref: rev-parse exit 1
```

## Scenario 5. Claim refused

- **Run** — the claim ref holds another holder line, then a sync. A new commit on `main` gives a sync that went on something to bring in.
- **Expected** — The line is `not synced — claimed by <that line>`; `git for-each-ref` of `refs/heads` and `refs/wave-method` and `git worktree list` are unchanged.
- **Seen** — `git update-ref` refused the take with exit 128, the sync ended after reading the holder, and both snapshots match; the other run's claim stayed. Line: `All features: not synced — claimed by other-plan sync 2026-11-28 21:00 run 0badc0de`. As "Target claim" says, only the unreachable holder blob of the refused take is new.
- **Result** — pass.

```bash
# setup
printf 'note on main\n' > b.txt
git add b.txt
git commit -m "main: add a note"
foreign=$(printf '%s\n' "other-plan sync 2026-11-28 21:00 run 0badc0de" | git hash-object -w --stdin)
git update-ref refs/wave-method/claims/integration/all-features "$foreign" 0000000000000000000000000000000000000000
git for-each-ref refs/heads refs/wave-method
git worktree list
git for-each-ref refs/heads refs/wave-method > ../refs.before; git worktree list > ../worktrees.before
# the sync, step 1
token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n'); now=$(date '+%Y-%m-%d %H:%M')
oid=$(printf '%s\n' "rehearsal sync $now run $token" | git hash-object -w --stdin)
git update-ref refs/wave-method/claims/integration/all-features "$oid" 0000000000000000000000000000000000000000
git cat-file -p refs/wave-method/claims/integration/all-features
# checks
git for-each-ref refs/heads refs/wave-method
git worktree list
git for-each-ref refs/heads refs/wave-method | cmp - ../refs.before
git worktree list | cmp - ../worktrees.before
git log -1 --format=%s integration/all-features
git -C ../repo.worktrees/integration-all-features status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features rev-parse -q --verify MERGE_HEAD
# end of the scenario: the other holder releases its claim
git update-ref -d refs/wave-method/claims/integration/all-features "75b77c4a36005db37bf34c2670436abf1f6efd2d"
```

```text
before and after (identical):
04158d2abe43bd612cd37b3d30d4ccbff82b2701 commit refs/heads/integration/all-features
976ca862f650e1d35188d36af01404bb2288fea3 commit refs/heads/integration/alpha
2b2fdb56f17af9c7c3eda820f4c74b9105975664 commit refs/heads/integration/beta
c57af3a21bf0a4b91fe9dfc043ad6b744ad21d8d commit refs/heads/main
75b77c4a36005db37bf34c2670436abf1f6efd2d blob refs/wave-method/claims/integration/all-features
worktrees, before and after:
<scratch>/repo                                     c57af3a [main]
<scratch>/repo.worktrees/integration-all-features  04158d2 [integration/all-features]
<scratch>/repo.worktrees/integration-alpha         976ca86 [integration/alpha]
<scratch>/repo.worktrees/integration-beta          2b2fdb5 [integration/beta]
update-ref exit 128:
fatal: update_ref failed for ref 'refs/wave-method/claims/integration/all-features': cannot lock ref 'refs/wave-method/claims/integration/all-features': reference already exists
holder: other-plan sync 2026-11-28 21:00 run 0badc0de
cmp of refs: exit 0; cmp of worktrees: exit 0
log -1: All features: bring in integration/alpha
status --porcelain --untracked-files=no: no output
rev-parse -q --verify MERGE_HEAD: exit 1
```

## Scenario 6. Checked out elsewhere

- **Run** — remove the all-features worktree, check the branch out in the main checkout, then a sync.
- **Expected** — The line is `not synced — checked out at <main checkout path>`; the claim ref is released; nothing else changed.
- **Seen** — Step 2 found `refs/heads/integration/all-features` at the main checkout, and the sync released its claim and ended. Refs, worktrees and the main checkout's HEAD match the snapshots, and the all-features worktree folder was not created. Line: `All features: not synced — checked out at <scratch>/repo`.
- **Result** — pass.

```bash
# setup
git worktree remove ../repo.worktrees/integration-all-features
git checkout integration/all-features
git for-each-ref refs/heads refs/wave-method
git worktree list
git for-each-ref refs/heads refs/wave-method > ../refs.before; git worktree list > ../worktrees.before; git rev-parse HEAD > ../head.before
git status --porcelain --untracked-files=no
# the sync, step 1
token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n'); now=$(date '+%Y-%m-%d %H:%M')
oid=$(printf '%s\n' "rehearsal sync $now run $token" | git hash-object -w --stdin)
git update-ref refs/wave-method/claims/integration/all-features "$oid" 0000000000000000000000000000000000000000
git cat-file -p refs/wave-method/claims/integration/all-features
# step 2
git worktree list --porcelain
# release
git update-ref -d refs/wave-method/claims/integration/all-features "5373fa5db843bcd87d1b0d91b9c7d82087821868"
# checks
git for-each-ref refs/heads refs/wave-method
git worktree list
git for-each-ref refs/heads refs/wave-method | cmp - ../refs.before
git worktree list | cmp - ../worktrees.before
git rev-parse HEAD | cmp - ../head.before
git rev-parse --abbrev-ref HEAD
git rev-parse -q --verify refs/wave-method/claims/integration/all-features
git log -1 --format=%s integration/all-features
git status --porcelain --untracked-files=no
git rev-parse -q --verify MERGE_HEAD
ls -d ../repo.worktrees/integration-all-features
```

```text
before and after (identical):
04158d2abe43bd612cd37b3d30d4ccbff82b2701 commit refs/heads/integration/all-features
976ca862f650e1d35188d36af01404bb2288fea3 commit refs/heads/integration/alpha
2b2fdb56f17af9c7c3eda820f4c74b9105975664 commit refs/heads/integration/beta
c57af3a21bf0a4b91fe9dfc043ad6b744ad21d8d commit refs/heads/main
worktrees, before and after:
<scratch>/repo                              04158d2 [integration/all-features]
<scratch>/repo.worktrees/integration-alpha  976ca86 [integration/alpha]
<scratch>/repo.worktrees/integration-beta   2b2fdb5 [integration/beta]
claim exit 0: rehearsal sync 2026-11-28 21:03 run a9b9fe72
step 2, first entry of worktree list --porcelain:
  worktree <scratch>/repo
  HEAD 04158d2abe43bd612cd37b3d30d4ccbff82b2701
  branch refs/heads/integration/all-features
release exit 0
cmp of refs, worktrees and HEAD: exit 0 each; HEAD is integration/all-features
claim ref: rev-parse exit 1
log -1: All features: bring in integration/alpha
status --porcelain --untracked-files=no (main checkout): no output
rev-parse -q --verify MERGE_HEAD (main checkout): exit 1
ls of the all-features worktree folder: exit 2
```

## Extra check. Branch without a worktree, `main` ahead

Not one of the acceptance scenarios: it runs the two commands of the sync that they do not reach.

- **Run** — switch the main checkout back to `main`, then a sync. The branch exists, has no worktree, and lacks the `main` commit of scenario 5.
- **Expected** — Step 3 adds the worktree for the existing branch; step 4 brings in `main` first, then reports the beta conflict again and leaves the worktree clean.
- **Seen** — Line: `All features: integration/all-features f99dc62 — brought in main · conflicts: integration/beta: a.txt`.
- **Result** — pass.

```bash
git checkout main
git for-each-ref refs/heads refs/wave-method
git worktree list
# step 1
token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n'); now=$(date '+%Y-%m-%d %H:%M')
oid=$(printf '%s\n' "rehearsal sync $now run $token" | git hash-object -w --stdin)
git update-ref refs/wave-method/claims/integration/all-features "$oid" 0000000000000000000000000000000000000000
# step 2
git worktree list --porcelain | grep -B2 'branch refs/heads/integration/all-features'
ls -d ../repo.worktrees/integration-all-features
# step 3
git rev-parse -q --verify refs/heads/integration/all-features
git worktree add ../repo.worktrees/integration-all-features integration/all-features
# step 4
git for-each-ref --format="%(refname:short)" --sort=refname refs/heads/integration/
git merge-base --is-ancestor main integration/all-features
git -C ../repo.worktrees/integration-all-features merge --no-ff main -m "All features: bring in main"
git merge-base --is-ancestor integration/alpha integration/all-features
git merge-base --is-ancestor integration/beta integration/all-features
git -C ../repo.worktrees/integration-all-features merge --no-ff integration/beta -m "All features: bring in integration/beta"
git -C ../repo.worktrees/integration-all-features diff --name-only --diff-filter=U
git -C ../repo.worktrees/integration-all-features merge --abort
# step 5
git update-ref -d refs/wave-method/claims/integration/all-features "9898687585755bc078b854ad2e5591c2edc63bf2"
# step 6 and checks
git rev-parse --short integration/all-features
git log -1 --format=%s integration/all-features
git merge-base --is-ancestor main integration/all-features
git -C ../repo.worktrees/integration-all-features status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features rev-parse -q --verify MERGE_HEAD
git for-each-ref refs/heads refs/wave-method
git rev-parse -q --verify refs/wave-method/claims/integration/all-features
```

```text
before: the four refs of scenario 6; <scratch>/repo c57af3a [main], no all-features worktree
claim exit 0: rehearsal sync 2026-11-28 21:03 run fb56f8c7
step 2: grep exit 1, ls exit 2
step 3: branch rev-parse exit 0; worktree add exit 0
step 4: main is-ancestor exit 1; merge exit 0
  integration/alpha is-ancestor exit 0
  integration/beta is-ancestor exit 1; merge exit 1; diff: a.txt; merge --abort exit 0
release exit 0; short head f99dc62
log -1: All features: bring in main
is-ancestor main: exit 0
status --porcelain --untracked-files=no: no output
rev-parse -q --verify MERGE_HEAD: exit 1
after:
f99dc62021ef1c8efcdd5519b887eea5ab903525 commit refs/heads/integration/all-features
976ca862f650e1d35188d36af01404bb2288fea3 commit refs/heads/integration/alpha
2b2fdb56f17af9c7c3eda820f4c74b9105975664 commit refs/heads/integration/beta
c57af3a21bf0a4b91fe9dfc043ad6b744ad21d8d commit refs/heads/main
claim ref: rev-parse exit 1
```

## Setup for scenarios 7–9

2026-11-29 · `git version 2.52.0.windows.1` · skill texts at `3ecef72`

A second rehearsal, in a new scratch folder, also written as `<scratch>`, with Git Bash (bash 5.2.37). It follows
"Integration target" (`skills/wave-run/autonomous.md`: the merge-record paragraph and step 2) and "All-features sync"
by hand, one command after another; `echo` lines that printed exit codes, tokens and claim oids are left out. Around
step 2 for `integration/beta` it also runs what the file puts there: the step 1 checks that apply to a missing branch,
the target claim, and its release at a stop. As above, `ls -d`, `git worktree list --porcelain` and
`git rev-parse --abbrev-ref HEAD` stand for the sync's step 2 checks. The scratch folder was removed at the end.

The setup gathers alpha into the all-features branch (`All features: integration/all-features 93ce1ba — brought in
integration/alpha`) and only then changes the same line on `main`.

```bash
cd "<scratch>"
git init -b main repo
cd repo
git config user.name "Wave rehearsal"
git config user.email "wave-rehearsal@example.invalid"
git config core.autocrlf false
printf 'greeting: hello\ncolour: blue\n' > a.txt
git add a.txt
git commit -m init
git worktree add -b integration/alpha ../repo.worktrees/integration-alpha main
printf 'greeting: hello from alpha\ncolour: blue\n' > ../repo.worktrees/integration-alpha/a.txt
git -C ../repo.worktrees/integration-alpha add a.txt
git -C ../repo.worktrees/integration-alpha commit -m "alpha: greet from alpha"
# the first sync, step 1
token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n'); now=$(date '+%Y-%m-%d %H:%M')
oid=$(printf '%s\n' "alpha sync $now run $token" | git hash-object -w --stdin)
git update-ref refs/wave-method/claims/integration/all-features "$oid" 0000000000000000000000000000000000000000
git cat-file -p refs/wave-method/claims/integration/all-features
# step 2
git worktree list --porcelain | grep -B2 'branch refs/heads/integration/all-features'
ls -d ../repo.worktrees/integration-all-features
# step 3
git rev-parse -q --verify refs/heads/integration/all-features
git worktree add -b integration/all-features ../repo.worktrees/integration-all-features main
# step 4
git for-each-ref --format="%(refname:short)" --sort=refname refs/heads/integration/
git merge-base --is-ancestor main integration/all-features
git merge-base --is-ancestor integration/alpha integration/all-features
git -C ../repo.worktrees/integration-all-features merge --no-ff integration/alpha -m "All features: bring in integration/alpha"
# steps 5 and 6
git update-ref -d refs/wave-method/claims/integration/all-features "d96f7be9c3f5180cb1b7f0a2248d94d3d7a88bf1"
git rev-parse --short integration/all-features
# then the other change of the same line, on main
printf 'greeting: hello from main\ncolour: blue\n' > a.txt
git add a.txt
git commit -m "main: greet from main"
git for-each-ref refs/heads refs/wave-method
git worktree list
```

## Scenario 7. Conflict at creation

- **Run** — "Integration target", step 2, for `integration/beta`, which is missing, while `main` conflicts with the work gathered in `integration/all-features`.
- **Expected** — The sync line names `conflicts: main: <file>`; the stop line names `<file>` and the all-features worktree; `git for-each-ref refs/heads refs/wave-method` shows no `integration/beta` and no claim; `git worktree list` shows no `integration-beta`; the heads of `main`, `integration/alpha` and `integration/all-features` are the ones after the sync.
- **Seen** — Sync line: `All features: integration/all-features 93ce1ba — brought in nothing new · conflicts: main: a.txt`. Item 1 created beta from `integration/all-features`, item 2 hit the same conflict with `a.txt` unmerged, and the commands item 2 lists for that case all exited 0. Stop line: `Stop target-conflict: main conflicts with integration/all-features in a.txt — next: in <scratch>/repo.worktrees/integration-all-features run git merge --no-ff main, resolve and commit, then run the same command again`. No beta branch, beta worktree or claim is left; the three heads are the same after the sync and after the stop.
- **Result** — pass.

```bash
git for-each-ref refs/heads refs/wave-method
git worktree list
# step 1: the checks and the target claim
git worktree list --porcelain | grep -B2 'branch refs/heads/integration/beta'
ls -d ../repo.worktrees/integration-beta
token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n'); now=$(date '+%Y-%m-%d %H:%M')
oid=$(printf '%s\n' "beta wave 1 $now run $token" | git hash-object -w --stdin)
git update-ref refs/wave-method/claims/integration/beta "$oid" 0000000000000000000000000000000000000000
git cat-file -p refs/wave-method/claims/integration/beta
# step 2, item 1: the branch is missing, so the sync runs first
git rev-parse -q --verify refs/heads/integration/beta
# sync step 1, with the run's token
now=$(date '+%Y-%m-%d %H:%M')
oid=$(printf '%s\n' "beta sync $now run 7535f1e8" | git hash-object -w --stdin)
git update-ref refs/wave-method/claims/integration/all-features "$oid" 0000000000000000000000000000000000000000
git cat-file -p refs/wave-method/claims/integration/all-features
# sync step 2
git worktree list --porcelain | grep -B2 'branch refs/heads/integration/all-features'
git -C ../repo.worktrees/integration-all-features rev-parse --abbrev-ref HEAD
git -C ../repo.worktrees/integration-all-features status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features rev-parse -q --verify MERGE_HEAD
# sync step 4
git for-each-ref --format="%(refname:short)" --sort=refname refs/heads/integration/
git merge-base --is-ancestor main integration/all-features
git -C ../repo.worktrees/integration-all-features merge --no-ff main -m "All features: bring in main"
git -C ../repo.worktrees/integration-all-features diff --name-only --diff-filter=U
git -C ../repo.worktrees/integration-all-features merge --abort
git merge-base --is-ancestor integration/alpha integration/all-features
# sync steps 5 and 6
git update-ref -d refs/wave-method/claims/integration/all-features "8361d0bc57bc79c0bc4d852f2d09fa8e9f511795"
git rev-parse --short integration/all-features
git rev-parse main integration/alpha integration/all-features
# item 1: create the branch
git rev-parse -q --verify refs/heads/integration/all-features
git worktree add -b integration/beta ../repo.worktrees/integration-beta integration/all-features
# item 2
git merge-base --is-ancestor main integration/beta
git -C ../repo.worktrees/integration-beta merge --no-ff main -m "Integration beta: bring in main"
git -C ../repo.worktrees/integration-beta diff --name-only --diff-filter=U
git -C ../repo.worktrees/integration-beta merge --abort
git rev-parse integration/beta
git worktree remove ../repo.worktrees/integration-beta
git update-ref -d refs/heads/integration/beta 93ce1ba6ad1bb271e3ee63ee4e7e709c206315b5
git worktree list --porcelain | grep -B2 'branch refs/heads/integration/all-features'
# the stop releases the target claim
git update-ref -d refs/wave-method/claims/integration/beta "72ae61ca96987664616bcbf438ab997f410709f3"
# checks
git for-each-ref refs/heads refs/wave-method
git worktree list
git rev-parse main integration/alpha integration/all-features
ls -d ../repo.worktrees/integration-beta
git rev-parse --abbrev-ref HEAD
git status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features rev-parse -q --verify MERGE_HEAD
```

```text
before:
93ce1ba6ad1bb271e3ee63ee4e7e709c206315b5 commit refs/heads/integration/all-features
5fe6b50708907197d80b81b5db3939ca077e8564 commit refs/heads/integration/alpha
4fdc2beb4830e56a6856dac93f278d5106b7df39 commit refs/heads/main
<scratch>/repo                                     4fdc2be [main]
<scratch>/repo.worktrees/integration-all-features  93ce1ba [integration/all-features]
<scratch>/repo.worktrees/integration-alpha         5fe6b50 [integration/alpha]
step 1: grep exit 1, ls exit 2
target claim exit 0: beta wave 1 2026-11-29 00:39 run 7535f1e8
item 1: rev-parse of integration/beta exit 1
sync claim exit 0: beta sync 2026-11-29 00:39 run 7535f1e8
sync step 2: on integration/all-features; status no output; MERGE_HEAD exit 1
sync step 4 sources: integration/all-features, integration/alpha
  main is-ancestor exit 1; merge exit 1:
    CONFLICT (content): Merge conflict in a.txt
  diff --name-only --diff-filter=U: a.txt
  merge --abort exit 0
  integration/alpha is-ancestor exit 0
sync release exit 0; short head 93ce1ba
heads after the sync (main, integration/alpha, integration/all-features):
4fdc2beb4830e56a6856dac93f278d5106b7df39
5fe6b50708907197d80b81b5db3939ca077e8564
93ce1ba6ad1bb271e3ee63ee4e7e709c206315b5
item 1: worktree add exit 0: HEAD is now at 93ce1ba All features: bring in integration/alpha
item 2: main is-ancestor exit 1; merge exit 1:
    CONFLICT (content): Merge conflict in a.txt
  diff --name-only --diff-filter=U: a.txt
  merge --abort exit 0
  rev-parse integration/beta: 93ce1ba6ad1bb271e3ee63ee4e7e709c206315b5
  worktree remove exit 0; update-ref -d exit 0
  all-features worktree: <scratch>/repo.worktrees/integration-all-features
target claim release exit 0
after:
93ce1ba6ad1bb271e3ee63ee4e7e709c206315b5 commit refs/heads/integration/all-features
5fe6b50708907197d80b81b5db3939ca077e8564 commit refs/heads/integration/alpha
4fdc2beb4830e56a6856dac93f278d5106b7df39 commit refs/heads/main
<scratch>/repo                                     4fdc2be [main]
<scratch>/repo.worktrees/integration-all-features  93ce1ba [integration/all-features]
<scratch>/repo.worktrees/integration-alpha         5fe6b50 [integration/alpha]
heads after the stop (main, integration/alpha, integration/all-features):
4fdc2beb4830e56a6856dac93f278d5106b7df39
5fe6b50708907197d80b81b5db3939ca077e8564
93ce1ba6ad1bb271e3ee63ee4e7e709c206315b5
ls of the beta worktree folder: exit 2
main checkout on main, status no output; all-features worktree status no output, MERGE_HEAD exit 1
```

## Scenario 8. Resolved, run again

- **Run** — after scenario 7, do what the stop line says in the all-features worktree (`git merge --no-ff main`, resolve, commit), then step 2 for `integration/beta` again.
- **Expected** — `integration/beta` exists; `git merge-base --is-ancestor main integration/beta` and the same for `integration/alpha` exit 0; `git log --format=%s integration/beta` has no `Integration beta: bring in main`.
- **Seen** — The sync brought in nothing: `All features: integration/all-features 4e42702 — brought in nothing new`. Beta was created from that head, item 2's ancestor test succeeded, so no merge ran. Both ancestor checks exited 0, and the log has no `Integration beta: bring in main`.
- **Result** — pass.

```bash
cd ../repo.worktrees/integration-all-features
git merge --no-ff main
git diff --name-only --diff-filter=U
printf 'greeting: hello from alpha and main\ncolour: blue\n' > a.txt
git add a.txt
git commit --no-edit
git log -1 --format=%s
cd ../../repo
git merge-base --is-ancestor main integration/all-features
git for-each-ref refs/heads refs/wave-method
git worktree list
# step 1: the checks and the target claim
git worktree list --porcelain | grep -B2 'branch refs/heads/integration/beta'
ls -d ../repo.worktrees/integration-beta
token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n'); now=$(date '+%Y-%m-%d %H:%M')
oid=$(printf '%s\n' "beta wave 1 $now run $token" | git hash-object -w --stdin)
git update-ref refs/wave-method/claims/integration/beta "$oid" 0000000000000000000000000000000000000000
git cat-file -p refs/wave-method/claims/integration/beta
# step 2, item 1: the branch is missing, so the sync runs first
git rev-parse -q --verify refs/heads/integration/beta
# sync step 1
now=$(date '+%Y-%m-%d %H:%M')
oid=$(printf '%s\n' "beta sync $now run $token" | git hash-object -w --stdin)
git update-ref refs/wave-method/claims/integration/all-features "$oid" 0000000000000000000000000000000000000000
git cat-file -p refs/wave-method/claims/integration/all-features
# sync step 2
git worktree list --porcelain | grep -B2 'branch refs/heads/integration/all-features'
git -C ../repo.worktrees/integration-all-features rev-parse --abbrev-ref HEAD
git -C ../repo.worktrees/integration-all-features status --porcelain --untracked-files=no
git -C ../repo.worktrees/integration-all-features rev-parse -q --verify MERGE_HEAD
# sync step 4
git for-each-ref --format="%(refname:short)" --sort=refname refs/heads/integration/
git merge-base --is-ancestor main integration/all-features
git merge-base --is-ancestor integration/alpha integration/all-features
# sync steps 5 and 6
git update-ref -d refs/wave-method/claims/integration/all-features "1fdd392f4f678b3ba9c931dd7a3174accf2089b7"
git rev-parse --short integration/all-features
# item 1: create the branch
git rev-parse -q --verify refs/heads/integration/all-features
git worktree add -b integration/beta ../repo.worktrees/integration-beta integration/all-features
# item 2
git merge-base --is-ancestor main integration/beta
# checks
git merge-base --is-ancestor main integration/beta
git merge-base --is-ancestor integration/alpha integration/beta
git log --format=%s integration/beta
cat ../repo.worktrees/integration-beta/a.txt
# the rehearsed run ends here: release the target claim
git update-ref -d refs/wave-method/claims/integration/beta "12023fd6464480f938a38d431b4d3c0b9af0d091"
git for-each-ref refs/heads refs/wave-method
git worktree list
```

```text
by hand in the all-features worktree: merge exit 1, diff: a.txt; commit exit 0:
  Merge branch 'main' into integration/all-features
  main is-ancestor integration/all-features: exit 0
step 1: grep exit 1, ls exit 2
target claim exit 0: beta wave 1 2026-11-29 00:40 run 1d13b4af
item 1: rev-parse of integration/beta exit 1
sync claim exit 0: beta sync 2026-11-29 00:40 run 1d13b4af
sync step 2: on integration/all-features; status no output; MERGE_HEAD exit 1
sync step 4 sources: integration/all-features, integration/alpha
  is-ancestor exit 0 for main and integration/alpha
sync release exit 0; short head 4e42702
item 1: worktree add exit 0: HEAD is now at 4e42702 Merge branch 'main' into integration/all-features
item 2: main is-ancestor exit 0, no merge
git merge-base --is-ancestor main integration/beta: exit 0
git merge-base --is-ancestor integration/alpha integration/beta: exit 0
git log --format=%s integration/beta:
  Merge branch 'main' into integration/all-features
  All features: bring in integration/alpha
  main: greet from main
  init
  alpha: greet from alpha
a.txt in beta's worktree:
  greeting: hello from alpha and main
  colour: blue
target claim release exit 0
after:
4e42702817b27d2a5d036845eb8ea10ea971e4b2 commit refs/heads/integration/all-features
5fe6b50708907197d80b81b5db3939ca077e8564 commit refs/heads/integration/alpha
4e42702817b27d2a5d036845eb8ea10ea971e4b2 commit refs/heads/integration/beta
4fdc2beb4830e56a6856dac93f278d5106b7df39 commit refs/heads/main
<scratch>/repo                                     4fdc2be [main]
<scratch>/repo.worktrees/integration-all-features  4e42702 [integration/all-features]
<scratch>/repo.worktrees/integration-alpha         5fe6b50 [integration/alpha]
<scratch>/repo.worktrees/integration-beta          4e42702 [integration/beta]
```

## Scenario 9. Merge record while the all-features branch is behind

- **Run** — a new commit on `main` leaves `integration/all-features` behind; a feature branch of a plan `p` is then merged into `main` with `--no-ff`. With `integration/p` missing, the merge-record check of "Integration target".
- **Expected** — `git branch --merged integration/all-features "feat/p/*"` does not list the branch, `git branch --merged main "feat/p/*"` does, and `git log --merges --ancestry-path --format=%h <branch>..main` ends with the merge commit's hash.
- **Seen** — `integration/p` is missing and `integration/all-features` exists, so both `main` and it are checked. The list for all-features is empty; the list for `main` has `feat/p/F1-x` (marked `+`, as it is checked out in a worktree), so the feature counts as merged; being merged into `main`, its hash is read against `main`: `b208f9c`, the merge commit. The check changed no ref.
- **Result** — pass.

```bash
# setup
printf 'later note on main\n' > b.txt
git add b.txt
git commit -m "main: add a note"
git merge-base --is-ancestor main integration/all-features
git worktree add -b feat/p/F1-x ../repo.worktrees/p-F1 main
printf 'feature x\n' > ../repo.worktrees/p-F1/x.txt
git -C ../repo.worktrees/p-F1 add x.txt
git -C ../repo.worktrees/p-F1 commit -m "p F1: add x"
git merge --no-ff feat/p/F1-x -m "Merge feat/p/F1-x"
git rev-parse --short HEAD
git for-each-ref refs/heads refs/wave-method
# which branches the paragraph checks
git rev-parse -q --verify refs/heads/integration/p
git rev-parse -q --verify refs/heads/integration/all-features
# the check
git branch --merged integration/all-features "feat/p/*"
git branch --merged main "feat/p/*"
git log --merges --ancestry-path --format=%h feat/p/F1-x..main
git for-each-ref refs/heads refs/wave-method
```

```text
setup: main is-ancestor integration/all-features exit 1 (behind); merge commit b208f9c
refs before and after the check (identical):
d8997120e99872821c7876aba85d2b17951c3b29 commit refs/heads/feat/p/F1-x
4e42702817b27d2a5d036845eb8ea10ea971e4b2 commit refs/heads/integration/all-features
5fe6b50708907197d80b81b5db3939ca077e8564 commit refs/heads/integration/alpha
4e42702817b27d2a5d036845eb8ea10ea971e4b2 commit refs/heads/integration/beta
b208f9c2512151d88c80c82f78c56575d121ae55 commit refs/heads/main
rev-parse of integration/p: exit 1; of integration/all-features: exit 0
git branch --merged integration/all-features "feat/p/*": no output, exit 0
git branch --merged main "feat/p/*":
  + feat/p/F1-x
git log --merges --ancestry-path --format=%h feat/p/F1-x..main:
  b208f9c
```
