# P1. A Codex session never receives the whole shared reference
User problem: a Codex session never receives all of `wave-plan/layout.md`, so it can miss rules it has to follow ·
feature F1

## Cause

`skills/wave-plan/layout.md` is 68998 bytes (about 17500 tokens). One Codex tool call returns at most about 10000
tokens, also when the model asks for 18000, and keeps the head and the tail; models choose lower limits too (4000 to
6000 for whole files). A model that sees a long file also reads it by search, line range or headings only, and does the
same with short files.

Evidence, from the rollouts of the two runs of `docs/rehearsals/codex-escalated-writes.md`
(`~/.codex/sessions/2026/11/28/`), comparing every line of the fixture's skill files with every tool output:

- 14 threads opened `layout.md`; none received all of it. A default read drops lines 214–611.
- Both `wave_1` threads never received line 198 (an escalation justification names the plan); none of their 16
  justifications names the plan slug.
- A thread read `templates.md` (5.5 KB) by `Select-String -Context`, which stopped before the end of the review brief
  template; the brief it wrote has no `## Check` section.
- One thread's first read of `layout.md` was a headings search (`rg -n '^#'`): a reading rule written only inside
  `layout.md` would not have reached it.

## Approach

- Split the reference into `layout.md` and six `layout-*.md` files beside it, each at most 16000 bytes (about 4000
  tokens, a limit a thread chose to read `navigator.md` whole). The text moves word for word.
- `layout.md` keeps its name and holds a table "Files of this reference" (section → file). Every existing reference of
  the form `layout.md`, "<section>" stays as it is and is resolved through that table, so the other skill files do not
  change for it.
- "Who reads what" gets a table of the files each role reads.
- Each skill's own `SKILL.md` says to read the files whole, one per command: the first read of a thread is what its
  `SKILL.md` tells it, not what `layout.md` says.
- A unit test keeps the sizes, the table and the references right.
- A Codex rehearsal checks that the sessions now receive the files.

Not chosen:

- Keeping one file and telling every skill to read it in numbered parts: it needs line numbers that every edit moves,
  and the model must still obey.
- Rewriting every reference to name the new file: about 200 places, with conflicts with the plans not run yet.
- Subfolder `wave-plan/layout/`: relative references and installers work the same either way; flat names are shorter.

## Files and sections

Section names are the heading texts or the bold names of the current `layout.md`.

| File | Sections | Lines of the current `layout.md` |
|---|---|---|
| `layout.md` | Files of this reference (new) · Who reads what · Language · Run times · Skill paths · Version · Names · Commands | 1–67, 288–319 |
| `layout-plans.md` | Folders · Files of a plan folder · Statuses · Running waves · Problem log · Re-plan escalation · Markdown rules · Archive | 68–100, 320–434, 849–end |
| `layout-agents.md` | Model tiers · Tier gate · Lookup line · Environment capabilities · Parallel limit · Vendors | 101–182 |
| `layout-codex.md` | Git writes in Codex · Permissions in Codex · Trust · Stop `git-read-only` | 183–287 |
| `layout-flow.md` | Main readiness · Feature review · Flow · Auto-approval · Results of an autonomous run · Decision table | 435–546, 639–700 |
| `layout-integration.md` | Integration target · Target claim · Wait · Take over · Planning in autonomous flow · Assumed readings · Chained parts and the integration branch | 547–638, 701–795 |
| `layout-coordinated.md` | Coordinated runs · Steps · Coordinator claim | 796–848 |

The line numbers are those of the file at the plan's base; check each range against its headings before moving it.

Each new file starts with an H1 title and the line
``Part of the shared reference of the wave skills (`wave-plan/layout.md`, "Files of this reference").``

| File | H1 title |
|---|---|
| `layout-plans.md` | Plan folders, statuses and the problem log |
| `layout-agents.md` | Model tiers, capabilities and vendors |
| `layout-codex.md` | Codex: git writes and permissions |
| `layout-flow.md` | Review, flows and approval |
| `layout-integration.md` | The integration branch and autonomous planning |
| `layout-coordinated.md` | Runs under a coordinator |

Heading levels stay, except in `layout-integration.md`, where every moved heading goes up one level
(`### Integration target` → `## Integration target`, `#### Target claim` → `### Target claim`, and the same for
"Planning in autonomous flow" and its two sub-sections). In `layout-coordinated.md` `## Coordinated runs` stays.

After the model lookup blocks, at the end of "Vendors" in `layout-agents.md`, add the line:

> Git writes in Codex, its permission profile, trust and the stop `git-read-only`: `layout-codex.md`.

## Texts of `layout.md`

The sentence under the title gets one more clause:

> Single source of truth for the wave skills: layout, reading rules, model tiers and the tier gate, names, status rules
> and Markdown rules are changed here only — in this file and the `layout-*.md` files beside it.

Right after it, before "## Who reads what":

```
## Files of this reference

A skill file names a section as `layout.md`, "<section>"; this table says which file holds it. A section named in
quotes inside these files is found the same way.

| File | Sections |
|---|---|
| `layout.md` | Files of this reference · Who reads what · Language · Run times · Skill paths · Version · Names · Commands |
| `layout-plans.md` | Folders · Files of a plan folder · Statuses · Running waves · Problem log · Re-plan escalation · Markdown rules · Archive |
| `layout-agents.md` | Model tiers · Tier gate · Lookup line · Environment capabilities · Parallel limit · Vendors |
| `layout-codex.md` | Git writes in Codex · Permissions in Codex · Trust · Stop `git-read-only` |
| `layout-flow.md` | Main readiness · Feature review · Flow · Auto-approval · Results of an autonomous run · Decision table |
| `layout-integration.md` | Integration target · Target claim · Wait · Take over · Planning in autonomous flow · Assumed readings · Chained parts and the integration branch |
| `layout-coordinated.md` | Coordinated runs · Steps · Coordinator claim |

**Read every skill file whole**, each with a command that reads that file alone: never by a search, a line range or the
headings only, and never two skill files in one command. Codex cuts a long output in the middle, and a rule you did not
receive still binds you; when an output says it was cut, read the missing lines before you go on. Read the files your
row of "Who reads what" lists before you act, and any other file before the first step that needs a section of it.
```

In "Who reads what", after the existing table and before the paragraph "A wave file holds everything its wave needs":

```
Files of this reference each reader reads besides `layout.md` (a task subagent, a triage subagent and the navigator
read none of them; a coordinated step subagent reads its skill's row):

| Reader | Always | Only when |
|---|---|---|
| `wave-run` coordinator | `layout-plans.md`, `layout-agents.md`, `layout-flow.md` | autonomous flow or the flow form: `layout-integration.md`; a coordinated run: `layout-coordinated.md`; Codex: `layout-codex.md` |
| task-mode session | `layout-agents.md` | a coordinated run: `layout-coordinated.md`; Codex: `layout-codex.md` |
| `wave-plan` | `layout-plans.md`, `layout-agents.md`, `layout-flow.md` | autonomous flow of planning: `layout-integration.md`; a coordinated run: `layout-coordinated.md`; Codex: `layout-codex.md` |
| `wave-triage` coordinator | `layout-plans.md`, `layout-agents.md`, `layout-flow.md` | autonomous flow of planning: `layout-integration.md`; a coordinated run: `layout-coordinated.md`; Codex: `layout-codex.md` |
| `wave-status` | `layout-plans.md`, `layout-flow.md` | a plan or a triage in autonomous flow: `layout-integration.md` |
| `wave-auto` coordinator | `layout-agents.md`, `layout-flow.md`, `layout-integration.md`, `layout-coordinated.md` | Codex: `layout-codex.md` |
```

## Texts of the skills

Re-wrap to the width of each file (about 120 columns).

`wave-run/SKILL.md`, "## Layout", replaces the whole paragraph that starts "Read `wave-plan/layout.md` first":

> Read `wave-plan/layout.md` first, then the `layout-*.md` files beside it that its "Who reads what" lists for your
> role: each whole, with a command that reads that file alone, never by a search or a line range (a long output is cut
> in the middle). Together they are the single source of truth for the plan folder layout, **what the coordinator
> reads**, model tiers, branch and worktree names, status rules, "Running waves", the problem-log format and the
> Markdown rules, "Main readiness", "Feature review" and "Archive"; this skill does not repeat them.

`wave-plan/SKILL.md`, "## Layout", replaces the whole paragraph:

> Read `wave-plan/layout.md` first, then the `layout-*.md` files beside it that its "Who reads what" lists for
> `wave-plan`: each whole, with a command that reads that file alone, never by a search or a line range (a long output
> is cut in the middle). Together they are the single source of truth for the plan folder layout, which file holds what
> and when it is created, who reads what, model tiers, branch names, status rules, the problem-log format and the
> Markdown rules; this skill does not repeat them.

`wave-auto/SKILL.md`, "## Layout", replaces the whole paragraph:

> Read `wave-plan/layout.md` first, then the `layout-*.md` files beside it that its "Who reads what" lists for this
> coordinator: each whole, with a command that reads that file alone, never by a search or a line range. Above all
> "Flow", "Coordinated runs", "Model tiers", "Tier gate", "Environment capabilities", "Target claim" and "Results of an
> autonomous run". This skill does not repeat them. The navigator subagent reads `wave-auto/navigator.md`; the
> coordinator does not need it, except to know what it returns.

`wave-status/SKILL.md`, "## What to read": a new first paragraph, and the next line starts "Of the plans, read only the
following" in place of "Read only the following":

> Of the skill files, read `wave-plan/layout.md`, then the `layout-*.md` files beside it that its "Who reads what"
> lists for `wave-status`: each whole, with a command that reads that file alone, never by a search or a line range.

`wave-triage/SKILL.md`, right after "Folder layout and branch names come from `wave-plan/layout.md`.", in the same
paragraph:

> Read it first, then the `layout-*.md` files beside it that its "Who reads what" lists for `wave-triage`: each whole,
> with a command that reads that file alone, never by a search or a line range.

## Texts of the repository files

`README.md`:

- "Details: `skills/wave-plan/layout.md`, "Vendors"." → ``Details: `skills/wave-plan/layout-codex.md`, "Permissions in Codex".``
- `skills/wave-plan/layout.md#re-plan-escalation` → `skills/wave-plan/layout-plans.md#re-plan-escalation`
- `skills/wave-plan/layout.md#decision-table` → `skills/wave-plan/layout-flow.md#decision-table`
- "Customising", row "Models per tier": `wave-plan/layout-agents.md`, "Model tiers" (the rest of the cell as it is)
- "Customising", row "Plan layout, statuses, reading rules, Markdown rules": `wave-plan/layout.md` and the
  `layout-*.md` files it lists (single source of truth)

`skills/wave-plan/CHANGELOG.md`, last sentence of the `- Unreleased` item:

> The shared reference `wave-plan/layout.md` is split into files of at most 16000 bytes (`layout.md` says which file
> holds which section and who reads it), and every skill reads them whole, one per command: no Codex session of a
> rehearsal ever received all of the 69 KB file.

`CONTRIBUTING.md`: item 2, the first sentence names "`skills/wave-plan/layout.md` and the `layout-*.md` files beside
it" and says: "Each of these files stays at most 16000 bytes; `layout.md`, "Files of this reference", says which holds
what." Item 5, the code block gets `python skills/wave-plan/scripts/test_layout.py` after the checker tests.

`.github/workflows/release.yml`, step "Run checks": the same line after `test_status_check.py`.

## API of the test

`skills/wave-plan/scripts/test_layout.py`, standard library only, `unittest`, run as
`python skills/wave-plan/scripts/test_layout.py`; the skills folder is `Path(__file__).resolve().parents[2]`.

- `LIMIT = 16000`. Size of a file: its bytes after `\r\n` → `\n`.
- The table: the rows under the heading `## Files of this reference` of `wave-plan/layout.md`; the file is the name in
  backticks of the first cell, the sections are the second cell split at ` · `.
- A heading is a line of 2 to 6 `#` and a space, outside fenced blocks. A fence opens with 3 or more backticks and
  closes with a line of at least as many (the permission block is a 4-backtick fence that holds 3-backtick ones).
- Tests: (1) every `wave-plan/layout*.md` is at most `LIMIT`; (2) the table names exactly these files; (3) every
  heading of a file is in its row; (4) every name in a row is a heading of that file or stands there bold
  (`**name**`, `**name.**`, `**name:**`); (5) no name is in two rows; (6) for every `*.md` under the skills folder
  except `CHANGELOG.md`, with white space collapsed to one space, every quoted name that follows `layout.md` (regex
  ``layout\.md`?((?:,? "[^"]+")+)``, all names of a chain) is in the table, except a placeholder that starts with `<`
  (the new section writes `layout.md`, "<section>"); (7) every link
  `wave-plan/layout<…>.md#<anchor>` of `README.md` and `CONTRIBUTING.md` beside the skills folder names a heading of
  that file (anchor: lower case, backticks and punctuation other than `-` removed, spaces → `-`); skip when the file
  is not there (an installed copy).
- A failure names the file and the section or link.

## Rehearsal

One run, after the other tasks: the first run of `docs/rehearsals/codex-escalated-writes.md` ("Setup", "R1 · automatic
review", "Repeat") with the skills of the working folder, a new scratch folder `~/wave-rehearsal-<YYYYMMDD-HHMM>`
outside every repository and the temp folder, and a hand-written plan of the same shape. `~/.codex/config.toml` is not
edited (compare its SHA-256 before and after).

Evidence, per thread of the run that is not a reviewer (`thread_source` other than `guardian_review`): a line of a
skill file (after removing white space and non-ASCII characters, at least 25 characters long) is **received** when it
appears in a tool output of the thread or in a message injected into it (role `user` or `developer`).

| Thread | Required files |
|---|---|
| root (`wave-auto` coordinator) | `wave-auto/SKILL.md`; `layout.md`, `layout-agents.md`, `layout-codex.md`, `layout-flow.md`, `layout-integration.md`, `layout-coordinated.md` |
| each `wave` step | `wave-run/SKILL.md`, `task-mode.md`, `autonomous.md`; the resume also `merge.md`; `layout.md`, `layout-plans.md`, `layout-agents.md`, `layout-codex.md`, `layout-flow.md`, `layout-integration.md`, `layout-coordinated.md` |
| each `task` step | `wave-run/SKILL.md`, `task-mode.md`; `layout.md`, `layout-agents.md`, `layout-codex.md`, `layout-coordinated.md` |
| `status` step | `wave-status/SKILL.md`; `layout.md`, `layout-plans.md`, `layout-flow.md`, `layout-integration.md` |
| each `navigate` step | `wave-auto/navigator.md` |

Expectations:

- E1: every thread received every line of its required `layout*.md` files.
- E2: every thread received every line of its other required files.
- E3: the run ends as before: F1 merged into the integration branch, `main` unchanged, `status_check.py` silent.

Also record, without a verdict: how many escalation justifications name the plan slug; whether the review brief has
its `## Check` section.

Record in `docs/rehearsals/codex-split-layout.md`: setup (CLI version, source commit, model), the command, a table with
one row per thread (required files, missing line ranges, reads that were cut, sliced or combined), the results table of
E1–E3, findings, "Not verified". A step that differs from its expectation is a finding; nothing is fixed.

## Limits

- Only the shared reference is split. `wave-run/SKILL.md` (36.7 KB), `wave-auto/SKILL.md`, `wave-plan/SKILL.md` and
  `wave-status/SKILL.md` stay above 16000 bytes: a read with a low limit still cuts them (seen once: a task session
  with 5000 tokens, which the plan `task-mode-commit-rules` covers for the commit rules). `wave-run/SKILL.md` is about
  3 KB under the default limit.
- A model can still skip or slice a file; the test cannot see that, only a rehearsal can, and one run does not prove it
  for every run.
- Planning and triage in Codex are not rehearsed.
- No rule changes: no text of a rule is reworded, moved between roles or added, apart from the reading rule above.

## Acceptance tests

1. Nothing is lost. In the branch, this prints only the old line that starts "Single source of truth":

   ```bash
   python -I -X utf8 -c "import subprocess,glob,collections,re;b=subprocess.check_output(['git','merge-base','main','HEAD']).decode().strip();old=subprocess.check_output(['git','show',b+':skills/wave-plan/layout.md']).decode('utf-8');new=''.join(open(f,encoding='utf-8').read() for f in glob.glob('skills/wave-plan/layout*.md'));n=lambda t:collections.Counter(re.sub(r'^#+ ','# ',x) for x in t.splitlines() if x.strip());print(sorted((n(old)-n(new)).elements()))"
   ```

2. `wc -c skills/wave-plan/layout*.md`: seven files, each at most 16000.
3. `python skills/wave-plan/scripts/test_layout.py` → OK; with a part file padded over 16000 bytes, a section removed
   from the table, or a reference to a name that is not there, it fails and names it (tried on a copy, not committed).
4. `git grep -n "whole, with a command that reads that file alone" -- skills` finds `wave-auto`, `wave-plan`,
   `wave-run`, `wave-status` and `wave-triage` `SKILL.md` (a line break may split the words: then check by reading).
   Since the re-plan of 2026-11-28 the words are "in a tool call of its own": `solutions/P2-read-one-per-call.md`, test 2.
5. `git grep -n -E "layout\.md#" -- README.md CONTRIBUTING.md` prints nothing.
6. `python skills/wave-plan/scripts/test_status_check.py` → OK; `status_check.py` on every `examples/*/` → no output;
   `git diff --check main` → no output.
7. The rehearsal record exists and holds E1–E3 with their results.
