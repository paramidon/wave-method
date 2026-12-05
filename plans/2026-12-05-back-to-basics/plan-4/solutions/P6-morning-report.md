# P6. One morning report per night, led by what needs the user

User problem: the night driver writes one report per night, as a file and in its log, that starts with parked
features and stops, then lists features ready for review, then what did not start, then the waves that ran; a night
never reads as done while something stopped · feature F1

## Cause

`night/run.sh:885–911` (`summarize`) prints only a few `night:` lines to the service log at the end of a run: per
plan "ready for review" or "needs attention: <terminal detail>", parked features with their journal reason, "not
published", the halt and a last verdict. No file is written, nothing says which problems a parked feature has, when
its night re-plan ran or what it fixed, nothing lists the features ready for review with their test steps and merge
commands, nothing says which waves did not start, and the waves that ran are visible only as raw journal rows on
stderr (`night/state.sh:55–71`). The journal (`STATE_DIR/<night>.tsv`, format in `night/record.py:1–11` and part 3's
`solutions/P5-night-driver.md`, "Journal and selection (C)") and the tracking branch already hold every fact the
report needs.

## Approach

A new stdlib-only renderer `night/report.py`, called by `night/run.sh` once at the end of every run that knows its
night (after the night window is computed), rebuilds the **whole night's** report from two sources and replaces the
night's file atomically:

- the night journal (every call, cost, park, stop, skip, halt and push of the night, across restarts);
- the local plan branches of the clone (`refs/heads/plan/<slug>`): README tables, `problems.md`, `reviews/<feature>.md`,
  plus the local tips of the plan and feature refs.

Why a separate renderer instead of growing `summarize`: the report needs Markdown parsing of the plan (tables,
problem entries, briefs), which `skills/wave-plan/scripts/status_check.py` already does in Python; a Bash renderer
would be a second plan parser. Why re-render the whole night at each run instead of appending: a restart after a
reboot must not leave two half reports, and the journal is the single durable record (no second state).

`run.sh` keeps every decision (the exit code, what is a global stop); `report.py` only renders and adds one guard of
its own: its title says the night is done only when the exit code is 0 **and** it found nothing that needs the user.

Reuse: `status_check.py` functions `tables`, `mark`, `STATUS_WORDS`, `RUNNABLE`, `problems`, `task_features`,
`entry_features` (lines 14–100, 226–233); `record.py` class `Journal` for validation (`Journal(path).read()` raises
`ValueError` on a malformed journal); the brief splitter idea of the removed driver
(`git show abfd0a5^:scripts/wavedriver/report.py`, function `brief_sections`, lines 47–53): split a brief at
`^## <name>$` headings into a dict.

## Configuration

New optional config field `REPORT_DIR` (absolute directory, empty by default). Empty → the report goes only to the
log. Set → the report is also written to `REPORT_DIR/<night>.md` (`<night>` is the night date `YYYY-MM-DD`, the same
as the journal name). The example config sets `REPORT_DIR=/mnt/nas/wave-night/app` with a comment: a folder on the
NAS that the `wave-night` account may write; one folder per config; the night sessions never see it (only the driver
writes it); the report is never committed.

`night/run.sh` changes:

1. Line 26–27: add `REPORT_DIR` to the `unset` list and `REPORT_DIR=''` to the defaults before `source "$CONF"`.
2. `validate_locations` (lines 112–140): when `REPORT_DIR` is not empty it must start with `/`, must not be `/` and
   must not end with `/` (else `die "REPORT_DIR must be an absolute directory path: $REPORT_DIR"`); if it exists
   (`-e` or `-L`) it must be a directory and `canonical` (else `die "REPORT_DIR must be a canonical directory:
   $REPORT_DIR"`); append `REPORT_DIR` to the `locations` array so that the existing overlap loop refuses overlap with
   `REPO`, `WT`, `ROOT`, `QUEUE`, `CONF` and `STATE_DIR` ("REPORT_DIR and REPO must be separate locations: …").
   A directory that does not exist at start is **not** a config error: a NAS that is down must not cancel the night;
   the write fails at the end instead (step 5).
3. A new flag `REPORT_READY=''`, set to `1` right after `STATE=$STATE_DIR/$night_date.tsv` (line 934). Before it the
   night is unknown and no report is written (config errors, lock refused, outside the window): a run refused by the
   lock must never overwrite the report of the run that holds it.
4. A new function `report_night CODE [NOTE …]`, defined with the other helpers, that never exits:

   ```bash
   # Render the whole night's report, write it to REPORT_DIR and copy it into the log.
   # Returns nonzero when the report could not be rendered or written.
   report_night() {
       local code=$1 folder text line status
       local -a args=(--journal "$STATE" --night "$night_date" --window "$START-$END"
                      --repo "$REPO" --exit "$code")
       shift
       [[ -z $BUDGET_USD ]] || args+=(--budget "$BUDGET_USD")
       [[ -z $REPORT_DIR ]] || args+=(--out "$REPORT_DIR/$night_date.md")
       for folder in "${FOLDERS[@]}"; do
           args+=(--plan "$folder" "${SLUGS[$folder]-${MAIN_SLUGS[$folder]--}}")
       done
       for line in "$@"; do args+=(--note "$line"); done
       text=$(timeout -k 5s 120s python3 -I "$NIGHT/report.py" "${args[@]}" 9<&-)
       status=$?
       while IFS= read -r line; do printf 'night report: %s\n' "$line" >&2; done <<< "$text"
       (( status == 0 )) || note "the morning report could not be written (status $status)"
       return "$status"
   }
   ```

5. Call sites:
   - `die` becomes: `note "$*"`; when `REPORT_READY` is set, `report_night 2 "the night stopped: $*"` (its status is
     ignored); `exit 2`. Every `die` after line 934 (unusable state, changed identity, compromise halt, temp
     directory, `sync_main`, push URL, plugin, preflight, check changed main, shared slug, init) therefore leaves a
     report.
   - "interrupted during preflight" (line 956): `report_night 1 "interrupted by $INTERRUPTED during preflight"` before
     `exit 1`.
   - Line 968: `|| exit 2` becomes `|| die "cannot persist the night state: $STATE"`.
   - The end of the run replaces `finalize; summarize; exit` with:

     ```bash
     finalize
     summarize
     code=$?
     notes=()
     [[ -z $GLOBAL ]] || notes+=("stopped for safety: $GLOBAL")
     [[ -z $INTERRUPTED ]] || notes+=("interrupted by $INTERRUPTED; the next start recovers the open call")
     if ! report_night "$code" "${notes[@]}" && (( code == 0 )); then code=1; fi
     exit "$code"
     ```

     A report that cannot be written turns a clean exit 0 into exit 1; it never lowers an exit code.
6. The out-of-window exit (line 930) and every exit before `REPORT_READY` stay as they are (no report).

`night/wave-night.service`: one comment line under "Host requirements": `REPORT_DIR` from the config (for example a NAS
folder) must be writable by `wave-night`; the driver writes one Markdown report per night there with mode 0644.
`night/night.conf.example`: the field, its comment and `REPORT_DIR=/mnt/nas/wave-night/app` after `STATE_DIR`.

## Renderer API

```
python3 -I night/report.py --journal PATH --night YYYY-MM-DD --window HH:MM-HH:MM --repo DIR --exit {0,1,2}
                           [--budget DOLLARS] [--out FILE] [--plan FOLDER SLUG]... [--note TEXT]...
```

- stdout: the report (UTF-8 Markdown, LF line ends, trailing LF). Always printed when the arguments parse, even if
  the journal or a plan cannot be read.
- `--out`: also written to FILE atomically: a temporary file `.night-report-*` in the same directory
  (`tempfile.NamedTemporaryFile(dir=…, prefix=".night-report-", delete=False)`), write, flush, `os.fsync`, then
  `os.chmod(temp, 0o644)` inside `try/except OSError: pass` (some NAS mounts refuse chmod), `os.replace(temp, FILE)`;
  the temporary file is removed on any failure. The driver runs with umask 077; the explicit 0644 lets the user read
  the file from another machine.
- Exit status: 0 rendered (and written); 1 `--out` could not be written (stderr: `report: cannot write <FILE>:
  <error>`; stdout still has the report); 2 bad arguments (argparse).
- `--plan` is repeated in queue order; `SLUG` is `-` when the plan could not be read on main.
- Module functions, importable by tests (`sys.path.insert(0, str(<repo root>/"night"))`):

  ```python
  ROOT = Path(__file__).resolve().parents[1]           # wave-method clone
  sys.path.insert(0, str(ROOT / "skills/wave-plan/scripts"))
  sys.path.insert(0, str(Path(__file__).resolve().parent))
  from status_check import tables, mark, STATUS_WORDS, RUNNABLE, problems, task_features, entry_features
  from record import Journal

  @dataclass
  class Row:            # one journal row, detail decoded
      epoch: int; event: str; folder: str; subject: str; base: str; detail: str

  @dataclass
  class Feature:
      id: str; slug: str; title: str; status: str; waiting: str; branch: str; done_when: str

  @dataclass
  class Plan:
      folder: str; slug: str; error: str | None
      features: list[Feature]; waves: list[tuple[str, str]]            # (wave, status word)
      tasks: list[tuple[str, str, str, str]]                            # (id, feature, wave, status word)
      entries: dict[str, tuple[bool, set[str], str]]                    # id -> (planned, owner features, essence)
      briefs: dict[str, dict[str, str]]                                 # feature id -> sections ("header", "Essence", …)
      tips: dict[str, str]                                              # full ref -> local OID (plan and feature refs)

  def read_journal(path: Path) -> tuple[list[Row], str | None]
  def read_plan(repo: Path, folder: str, slug: str) -> Plan
  def render(night: str, window: str, exit_code: int, budget: str | None,
             plans: list[Plan], rows: list[Row], journal_error: str | None, notes: list[str]) -> str
  def write_report(path: Path, text: str) -> None
  def main(argv: list[str] | None = None) -> int
  ```

  Use `from __future__ import annotations` so the annotations work on Python 3.9.

## Algorithm

### Reading the journal

`read_journal`: missing file → `([], None)`. Otherwise validate with `Journal(path).read()`; a `ValueError` or
`OSError` → `([], "<error text>")`. Then split the bytes (UTF-8) into lines; each line has seven tab fields
`v1 epoch event folder subject base detail`; decode the detail with
`re.sub(r"%(09|0D|0A|25)", lambda m: chr(int(m[1], 16)), detail)` (one pass). Rows keep file order.

### Reading a plan

`read_plan(repo, folder, slug)`: slug `-` → `Plan(error="not read in this run")` (the run stopped before it read
the plan on main). Otherwise run git
through one helper: `subprocess.run(["git", "-C", repo, "--no-optional-locks", *args], capture_output=True,
timeout=60, env=os.environ | {"GIT_TERMINAL_PROMPT": "0"}, stdin=subprocess.DEVNULL)`; a nonzero status or timeout
sets `error="cannot read plan/<slug>: <first stderr line>"`.

- `git show refs/heads/plan/<slug>:<folder>/README.md` → `tables(lines, lambda *a: None)`; Features rows give
  `Feature(id=ID, slug=Slug without backticks, title=Title, status=STATUS_WORDS.get(mark(Status), "-"),
  waiting=Waiting for, branch=Branch without backticks or f"feat/{slug}/{ID}-{Slug}", done_when=Done when)`;
  Waves rows give `(Wave, status word)`; Tasks rows give `(ID, Feature, Wave, status word)`.
- `git show refs/heads/plan/<slug>:<folder>/problems.md` (a missing file is no error) → `problems(lines)`; for each
  entry that is open (`opened` true) store `(planned, entry_features(items, task_features(parsed)), essence)`;
  essence = group 1 of `^- \*\*\[I\d+ · [^\]]*\] (.*?)\*\*` on the entry's first line, else `""`.
- `git ls-tree --name-only refs/heads/plan/<slug> <folder>/reviews/` → for each feature, the file whose name starts
  with `<ID>-` and ends with `.md`; `git show` it and split into sections: text before the first `## ` heading is
  `"header"`, then one key per `## <name>` heading, values stripped.
- `git for-each-ref --format="%(refname) %(objectname)" refs/heads/plan/<slug> refs/heads/feat/<slug>/` → `tips`.

### Facts derived from the rows (per queued folder)

- **calls**: each `begin-wave` / `begin-replan` row paired with the next `cost` and `end-*` row of the same folder,
  subject and base. No end row → the call is still open.
- **parks**: `park` rows of the folder, in order, keyed by feature; plus features whose README status word is
  `parked` and that have no park row tonight ("parked before tonight").
- **terminal**: the last row of the folder among `stop`, `finish`, `skip`, and `end-*` rows whose detail starts with
  `stop ` (as `Journal.apply` does); its event, epoch and detail.
- **halt**: the last `halt` row (folder `-`).
- **pushes**: per ref, the last `push` row: pushed when its detail is `ok` and its base equals the ref's local tip in
  `Plan.tips`; otherwise "not pushed tonight" (no row, failed row, or a later local commit).
- **spent**: sum of the integer `cost` details; `unknown` = number of `cost` rows with detail `-`.

Detail cleanup for display (one function `clean(text)`): replace newlines and tabs with `; `, drop a trailing
` (result=<…> kind=<…>)`, replace ` [no-push]` with ` (branches not pushed)`, cut to 300 characters with `…`.

### Sections, in this order

```
# Night <night>: <verdict>

Window <START>–<END> · <n> calls, <first begin HH:MM>–<last end HH:MM> · spent $<x.xx>[ of $<budget>][, <k> calls without a cost] · exit <code>

## Needs you

### Parked features

<items or "Nothing.">

### Stops

<items or "Nothing.">

## Ready for review

<one ### block per feature, or "Nothing.">

## Did not start

<items or "Nothing.">

## Waves that ran

<table or "No call ran tonight.">
```

Times are local `HH:MM` (`time.strftime("%H:%M", time.localtime(epoch))`). Money: microdollars / 10^6 with two
decimals, rounded up (`Decimal(micro) / 1_000_000`, `quantize(Decimal("0.01"), ROUND_UP)`). With no calls the header
says `no calls`.

**Parked features** — one item per park, journal order first, then the "parked before tonight" ones:

```
- **F1 · <title>** · `<folder>` — parked at <HH:MM>: <reason>
  - Open problems: I2 — <essence>; I3 — <essence>
  - Night re-plan <HH:MM>–<HH:MM> for <entries of its begin row>: <result>; still open after it: <IDs>
  - Branch: `<branch>` · <pushed tonight | not pushed tonight>
  - Next: `/wave-plan <folder>` · `$wave-plan <folder>`
```

`reason`: the park detail; `entries=<IDs>: <text>` becomes `<text> (<IDs>)`; a guard reason (`guard: …`) stays as it
is; a parked-before-tonight feature says `parked before tonight: <Waiting for>`. "Open problems": the plan's open
entries whose owners include the feature (planned ones included, marked `(planned)`), in numeric order; none →
`none recorded`. The re-plan line appears only when a `begin-replan` row exists for (folder, feature); its
`entries=` token comes from the begin detail; result: the first word of the end detail (`verified`, `rejected`,
`reverted`), or `stopped: <clean(rest)>`, or `no end recorded`; "still open after it": the open (not planned) entries
of the feature now, or `none`.

**Stops** — in this order: every `--note` (`- **Night** — <note>`); the journal error
(`- **Night** — the night journal is unreadable: <error>`); the halt (`- **Night** — no more calls from <HH:MM>:
<clean(detail)>`); an open call (`- **<folder>** — the <wave N | re-plan F<k>> begun at <HH:MM> has no end; the next
start recovers it`); per queued folder, a `stop` terminal or an `end-*` stop
(`- **<folder>** — stopped at <HH:MM>[ in wave <N>]: <clean(detail)>`, where `stop <code>` loses its leading
`stop `); a plan error (`- **<folder>** — <error>`); refs not pushed tonight for a folder that has at least one
`push` row or a `finish` terminal (`- **<folder>** — not pushed tonight: <refs, comma-separated>`); a failed push row
(`- **<folder>** — push failed: <ref>: <detail>`). `finish` and `skip` terminals are not stops.

**Ready for review** — per queued folder, in queue order, each feature whose status word is `review` and that has no
park tonight:

```
### F2 · <title> · `<folder>`

- Branch: `<branch>` · <pushed tonight | not pushed tonight>[ · ready since <date time from the brief header>]
- <Essence section, joined to one line>
- How to test:
  1. <line>
  2. <line>
- Worth a look: <section joined to one line>          (only when present and not "nothing")
- Merge: `/wave-run <folder> merge F2` · `$wave-run <folder> merge F2`
```

No brief, or no "How to test" section → `- How to test: not recorded — <done_when>`. "ready since" is the text after
`👀 review since ` in the brief header, when present. Numbered lines of "How to test" are copied as they are, indented
by two spaces.

**Did not start** — per queued folder: the waves whose status word is `todo` or `failed` and that still have a task
with status `todo` or `failed` (`RUNNABLE` marks). Split their tasks into tasks of parked features (tonight's parks or
README `parked`) and the rest.

- a `skip` terminal → `- \`<folder>\` — skipped at <HH:MM>: <clean(detail)>; not started: wave <N>, …`
- a stop terminal → `- \`<folder>\` — not started: wave <N>, …; the plan stopped (see Stops)`
- a `finish` terminal, or only parked tasks left → `- \`<folder>\` — not started: wave <N>, … (only tasks of parked
  F<k>, …)`
- no terminal and no call of the folder → `- \`<folder>\` — not reached tonight; not started: wave <N>, …` (also when
  it has no runnable wave: then `not reached tonight`)
- a plan error → `- \`<folder>\` — not read: <error>`

**Waves that ran** — one row per call in journal order:

```
| Started | Ended | Plan | Call | Cost | Result |
|---|---|---|---|---|---|
| 22:01 | 22:14 | `plans/2026-01-01-first` | wave 1 | $0.25 | verified |
| 22:15 | 22:21 | `plans/2026-01-01-first` | re-plan F1 | $0.25 | verified |
```

Ended `—` for an open call; Cost `unknown` for `-`, `—` before a cost row; Result as in the re-plan line above.

### Verdict (the title)

1. `exit_code == 2` → `stopped for safety`.
2. else any item under "Parked features" or "Stops", or `exit_code != 0` → `needs attention`.
3. else no queued plan → `the queue is empty`.
4. else every queued folder has a `finish` terminal with detail `review` → `all queued plans are ready for review`.
5. else → `needs attention`.

So exit 0 with a stop in the report still reads "needs attention", and "ready for review" needs both a clean exit and
an empty "Needs you". Markdown of the report follows the repository's rules: a blank line before and after every
list, table and heading.

## Limits

- `report.py` never writes anything but `--out` and its temporary file, never changes Git, never calls the network,
  and never raises out of `main`: every reading error becomes a line of the report.
- It reads only the local clone (`REPO`); it does not fetch.
- The report is product text in English. It is never committed (it lives outside the repository).
- If a solution step contradicts the code (for example a status_check function signature), stop and report it; do
  not add a second plan parser.

## Acceptance tests

`night/tests/test_report.py` (task A) — cross-platform, needs only Python and git; every test builds a temporary
repository with a `plan/first` branch (README with Features, Waves, Tasks tables in the format of
`night/tests/support.py:153–171`, `problems.md`, `reviews/F2-feature-2.md`) and a journal file named
`2026-12-05.tsv` written with the seven-field format, epochs from `time.mktime` of fixed local times (22:01, 22:14, …):

1. Parked night (the five calls of `night/tests/test_night.py:229–239`: wave 1, re-plan F1, wave 2, wave 3, second
   plan's wave 1; park F1 with `entries=I2: still failing after tonight's re-plan`; finish rows `parked` and
   `review`; exit 1): the title is `# Night 2026-12-05: needs attention`; the first `## ` heading is `## Needs you`;
   the first item under `### Parked features` names `F1`, `I2 — check fails`, `Night re-plan 22:15–22:21 for I1` and
   `still open after it: I2`; `## Ready for review` has `F2` with both merge commands and the numbered steps of its
   brief; the headings appear in the order of the template; the table has exactly 5 rows.
2. Clean night (finish `review`, every push row `ok` with the current tips, exit 0): title `all queued plans are ready
   for review`, both Needs-you subsections say `Nothing.`.
3. Never done while stopped: the clean night plus one `stop` row with exit 0 → `needs attention`; the clean night with
   exit 1 → `needs attention`; exit 2 → `stopped for safety`.
4. Halt and skip: a `halt` row `deadline: the night window ended at 06:00` at 05:59 and a `skip` row for wave 4 → Stops
   has `no more calls from 05:59: deadline: …`; Did not start has `skipped at 05:59` and `wave 4`.
5. Push check: a feature ref moved after its `ok` push row → `not pushed tonight` both in Stops and on the Ready line.
6. Journal missing → renders with `no calls`; journal without its final LF → Stops has `the night journal is
   unreadable`, Ready for review still lists F2 from Git.
7. Brief missing → `How to test: not recorded — <Done when>`.
8. `--out`: the file equals stdout; on POSIX its mode is 0644; no `.night-report-*` file remains; `--out` into a
   missing directory → exit 1, stdout still holds the report, stderr names the path.
9. `--note` text is the first item under Stops; `--plan <folder> -` → Stops has `not read in this run` and Did not
   start has `not read`.
10. Sample for the review: `python -B night/tests/test_report.py sample` builds scenario 1 in a temporary
   repository, prints its report to stdout, removes the repository and exits 0; without arguments the file runs its
   tests (`unittest.main()`).

Driver tests (task B, Linux, `night/tests/test_night.py` and `night/tests/test_driver.py`):

11. `test_two_plans` with `REPORT_DIR` set: exactly one file `<REPORT_DIR>/<night>.md`; title `needs attention`; the
    first `## ` heading is `## Needs you` and its first item names F1 of the first plan with I2; Ready for review lists
    F2 of the first plan and F1 of the second; stderr has a line starting `night report: # Night `. The restart in the
    same night (`assert_restart_changes_nothing`) leaves one file with the same title.
12. The success variant (`test_two_plans_succeed_when_started_as_the_service_examples_show`, example config with
    `REPORT_DIR`): title `all queued plans are ready for review`.
13. `REPORT_DIR` inside `REPO` → exit 2, `must be separate locations`, zero calls, no report file.
14. `REPORT_DIR` configured but missing at run time, in a night that would exit 0 → exit 1, stderr says the morning
    report could not be written, and still holds the `night report:` lines.
15. A preflight failure after the night is known (the bwrap refusal of the existing driver tests) → exit 2, zero
    calls, the report file exists with title `stopped for safety` and the reason under Stops.
16. Outside the window → exit 0 and no report file.
