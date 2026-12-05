"""Build a morning report from the night journal and local plan branches."""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_UP, localcontext
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/wave-plan/scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
# Isolated CLI invocations do not inherit PYTHONDONTWRITEBYTECODE.
previous_bytecode_setting = sys.dont_write_bytecode
sys.dont_write_bytecode = True
try:
    from status_check import tables, mark, STATUS_WORDS, RUNNABLE, problems, task_features, entry_features
    from record import Journal
finally:
    sys.dont_write_bytecode = previous_bytecode_setting


@dataclass
class Row:
    epoch: int
    event: str
    folder: str
    subject: str
    base: str
    detail: str


@dataclass
class Feature:
    id: str
    slug: str
    title: str
    status: str
    waiting: str
    branch: str
    done_when: str


@dataclass
class Plan:
    folder: str
    slug: str
    error: str | None
    features: list[Feature] = field(default_factory=list)
    waves: list[tuple[str, str]] = field(default_factory=list)
    tasks: list[tuple[str, str, str, str]] = field(default_factory=list)
    entries: dict[str, tuple[bool, set[str], str]] = field(default_factory=dict)
    briefs: dict[str, dict[str, str]] = field(default_factory=dict)
    tips: dict[str, str] = field(default_factory=dict)


def read_journal(path: Path) -> tuple[list[Row], str | None]:
    try:
        data = Journal(path).read()
        rows = []
        for line in data.decode("utf-8").split("\n")[:-1]:
            _, epoch, event, folder, subject, base, detail = line.split("\t")
            detail = re.sub(r"%(09|0D|0A|25)", lambda match: chr(int(match[1], 16)), detail)
            epoch = int(epoch)
            time.localtime(epoch)
            rows.append(Row(epoch, event, folder, subject, base, detail))
        return rows, None
    except (ValueError, OSError, OverflowError) as error:
        return [], str(error)


def git(repo: Path, *args: str, optional_path: str | None = None) -> str:
    result = subprocess.run(
        ["git", "-C", repo, "--no-optional-locks", *args],
        capture_output=True, timeout=60, stdin=subprocess.DEVNULL,
        env=os.environ | {"GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C", "GIT_NO_LAZY_FETCH": "1"},
    )
    if result.returncode:
        stderr = result.stderr.decode("utf-8", errors="replace")
        if optional_path and (
            f"path '{optional_path}' does not exist in" in stderr
            or f"path '{optional_path}' exists on disk, but not in" in stderr
        ):
            return ""
        raise ValueError(next(iter(stderr.splitlines()), f"git {args[0]} exited {result.returncode}"))
    return result.stdout.decode("utf-8")


def brief_sections(text: str) -> dict[str, str]:
    parts = re.split(r"^## ([^\n]+)$", text, flags=re.MULTILINE)
    sections = {"header": parts[0].strip()}
    sections.update(
        (name.strip(), body.strip()) for name, body in zip(parts[1::2], parts[2::2])
    )
    return sections


def read_plan(repo: Path, folder: str, slug: str) -> Plan:
    if slug == "-":
        return Plan(folder, slug, "not read in this run")
    plan = Plan(folder, slug, None)
    ref = f"refs/heads/plan/{slug}"
    try:
        readme = git(repo, "show", f"{ref}:{folder}/README.md")
        parsed = tables(readme.splitlines(), lambda *args: None)
        for _, row in parsed["Features"]:
            feature_slug = row["Slug"].strip("`")
            branch = row["Branch"].strip("`")
            plan.features.append(Feature(
                row["ID"], feature_slug, row["Title"], STATUS_WORDS.get(mark(row["Status"]), "-"),
                row["Waiting for"], branch if branch and branch != "-" else
                f"feat/{slug}/{row['ID']}-{feature_slug}", row["Done when"],
            ))
        plan.waves = [(row["Wave"], STATUS_WORDS.get(mark(row["Status"]), "-"))
                      for _, row in parsed["Waves"]]
        plan.tasks = [(row["ID"], row["Feature"], row["Wave"], STATUS_WORDS.get(mark(row["Status"]), "-"))
                      for _, row in parsed["Tasks"]]
        path = f"{folder}/problems.md"
        lines = git(repo, "show", f"{ref}:{path}", optional_path=path).splitlines()
        owners = task_features(parsed)
        for entry, (line, opened, items, planned) in problems(lines).items():
            if opened:
                title = re.match(r"^- \*\*\[I\d+ · [^\]]*\] (.*?)\*\*", lines[line - 1])
                plan.entries[entry] = (planned, entry_features(items, owners), title[1] if title else "")
        reviews = git(repo, "ls-tree", "--name-only", ref, f"{folder}/reviews/").splitlines()
        for feature in plan.features:
            path = next((name for name in reviews if name.endswith(".md")
                         and Path(name).name.startswith(f"{feature.id}-")), None)
            if path is not None:
                plan.briefs[feature.id] = brief_sections(git(repo, "show", f"{ref}:{path}"))
        refs = git(repo, "for-each-ref", "--format=%(refname) %(objectname)",
                   ref, f"refs/heads/feat/{slug}/")
        plan.tips = {name: oid for name, oid in (line.split() for line in refs.splitlines())
                     if name == ref or name.startswith(f"refs/heads/feat/{slug}/")}
    except (ValueError, OSError, KeyError, subprocess.TimeoutExpired) as error:
        plan.error = f"cannot read plan/{slug}: {error}"
    return plan


@dataclass
class Call:
    begin: Row
    cost: Row | None = None
    end: Row | None = None

    @property
    def label(self) -> str:
        kind = "wave" if self.begin.event == "begin-wave" else "re-plan"
        return f"{kind} {self.begin.subject}"


def clean(text: str) -> str:
    text = re.sub(r"\r\n|[\r\n\t]", "; ", text)
    text = re.sub(r" \(result=[^ ]* kind=[^ ]*\)$", "", text)
    text = text.replace(" [no-push]", " (branches not pushed)")
    return text if len(text) <= 300 else text[:299] + "…"


def hhmm(row: Row) -> str:
    return time.strftime("%H:%M", time.localtime(row.epoch))


def money(micro: int) -> str:
    with localcontext() as context:
        context.prec = max(context.prec, len(str(micro)))
        amount = (Decimal(micro) / 1_000_000).quantize(Decimal("0.01"), rounding=ROUND_UP)
    return f"${amount}"


def result(call: Call) -> str:
    if call.end is None:
        return "no end recorded"
    if call.end.detail.startswith("stop "):
        return f"stopped: {clean(call.end.detail[5:])}"
    return call.end.detail.split(maxsplit=1)[0] if call.end.detail.strip() else "—"


def stop_row(row: Row | None) -> bool:
    return row is not None and (row.event == "stop" or
                                row.event.startswith("end-") and row.detail.startswith("stop "))


def branch_ref(feature: Feature) -> str:
    return f"refs/heads/{feature.branch}"


def push_status(plan: Plan, ref: str, pushes: dict[str, Row]) -> str:
    push = pushes.get(ref)
    if push and push.detail == "ok" and push.base == plan.tips.get(ref):
        return "pushed tonight"
    return "not pushed tonight"


def parked_item(plan: Plan, feature: Feature, park: Row | None,
                replan: Call | None, pushes: dict[str, Row]) -> str:
    if park:
        detail = clean(park.detail)
        reason = re.fullmatch(r"entries=([^:]+):\s*(.*)", detail)
        if reason:
            detail = f"{reason[2]} ({reason[1]})"
        why = f"parked at {hhmm(park)}: {detail}"
    else:
        why = f"parked before tonight: {feature.waiting}"
    entries = sorted((entry for entry, (_, owners, _) in plan.entries.items()
                      if feature.id in owners), key=lambda entry: int(entry[1:]))
    open_problems = []
    for entry in entries:
        planned, _, essence = plan.entries[entry]
        label = f"{entry} — {essence}" if essence else entry
        open_problems.append(f"{label} (planned)" if planned else label)
    lines = [
        f"- **{feature.id} · {feature.title}** · `{plan.folder}` — {why}",
        f"  - Open problems: {'; '.join(open_problems) or 'none recorded'}",
    ]
    if replan:
        match = re.search(r"(?:^|\s)entries=(\S+)", replan.begin.detail)
        end = hhmm(replan.end) if replan.end else "—"
        remaining = ", ".join(entry for entry in entries if not plan.entries[entry][0]) or "none"
        lines.append(
            f"  - Night re-plan {hhmm(replan.begin)}–{end} for {match[1] if match else '—'}: "
            f"{result(replan)}; still open after it: {remaining}"
        )
    if feature.branch:
        lines.append(f"  - Branch: `{feature.branch}` · {push_status(plan, branch_ref(feature), pushes)}")
    lines.append(f"  - Next: `/wave-plan {plan.folder}` · `$wave-plan {plan.folder}`")
    return "\n".join(lines)


def review_item(plan: Plan, feature: Feature, pushes: dict[str, Row]) -> str:
    brief = plan.briefs.get(feature.id, {})
    branch = f"- Branch: `{feature.branch}` · {push_status(plan, branch_ref(feature), pushes)}"
    since = re.search(r"👀 review since ([^\r\n]+)", brief.get("header", ""))
    if since:
        branch += f" · ready since {since[1].strip()}"
    lines = [f"### {feature.id} · {feature.title} · `{plan.folder}`", "", branch]
    essence = brief.get("Essence")
    if essence:
        lines.append(f"- {' '.join(essence.split())}")
    steps = brief.get("How to test")
    if steps:
        lines.extend(["- How to test:", ""])
        lines.extend(f"  {line}" if line else "" for line in steps.splitlines())
        lines.append("")
    else:
        lines.append(f"- How to test: not recorded — {feature.done_when}")
    worth = " ".join(brief.get("Worth a look", "").split())
    if worth and worth.casefold().rstrip(".") != "nothing":
        lines.append(f"- Worth a look: {worth}")
    command = f"wave-run {plan.folder} merge {feature.id}"
    lines.append(f"- Merge: `/{command}` · `${command}`")
    return "\n".join(lines)


def did_not_start(plan: Plan, terminal: Row | None, parked: set[str], calls: list[Call]) -> str:
    prefix = f"- `{plan.folder}` — "
    if plan.error:
        return f"{prefix}not read: {clean(plan.error)}"
    runnable = {STATUS_WORDS[marker] for marker in RUNNABLE}
    waves = [wave for wave, status in plan.waves if status in runnable
             and any(number == wave and state in runnable for _, _, number, state in plan.tasks)]
    if terminal and terminal.event == "skip" and terminal.subject != "-" and terminal.subject not in waves:
        waves.append(terminal.subject)
    waiting = f"not started: {', '.join('wave ' + wave for wave in waves)}" if waves else ""
    if terminal and terminal.event == "skip":
        skipped = f"skipped at {hhmm(terminal)}: {clean(terminal.detail)}"
        return prefix + "; ".join(filter(None, [skipped, waiting]))
    if stop_row(terminal):
        return f"{prefix}{waiting}; the plan stopped (see Stops)" if waiting else ""
    if terminal is None and not calls:
        return prefix + "; ".join(filter(None, ["not reached tonight", waiting]))
    owners = {feature for _, feature, wave, status in plan.tasks
              if wave in waves and status in runnable}
    if waiting and owners <= parked:
        return f"{prefix}{waiting} (only tasks of parked {', '.join(sorted(owners))})"
    return f"{prefix}{waiting}" if waiting else ""


def render(night: str, window: str, exit_code: int, budget: str | None,
           plans: list[Plan], rows: list[Row], journal_error: str | None, notes: list[str]) -> str:
    calls = []
    parks = {}
    terminals = {}
    pushes = {}
    halt = None
    for row in rows:
        if row.event in {"begin-wave", "begin-replan"}:
            calls.append(Call(row))
        elif row.event == "cost":
            calls[-1].cost = row
        elif row.event.startswith("end-"):
            calls[-1].end = row
        if row.event == "park":
            parks[row.folder, row.subject] = row
        elif row.event == "push":
            pushes[row.subject] = row
        elif row.event == "halt":
            halt = row
        if stop_row(row) or row.event in {"finish", "skip"}:
            terminals[row.folder] = row

    replan_calls = {(call.begin.folder, call.begin.subject): call for call in calls
                    if call.begin.event == "begin-replan"}
    plans_by_folder = {plan.folder: plan for plan in plans}
    features = {(plan.folder, feature.id): feature for plan in plans for feature in plan.features}
    parked = []
    for key, park in parks.items():
        if park.folder in plans_by_folder:
            feature = features.get(key, Feature(park.subject, "", "Title unavailable", "", "", "", ""))
            parked.append(parked_item(plans_by_folder[park.folder], feature, park, replan_calls.get(key), pushes))
    for key, feature in features.items():
        if feature.status == "parked" and key not in parks:
            parked.append(parked_item(plans_by_folder[key[0]], feature, None, replan_calls.get(key), pushes))

    stops = [f"- **Night** — {clean(note)}" for note in notes]
    if journal_error:
        stops.append(f"- **Night** — the night journal is unreadable: {clean(journal_error)}")
    if halt:
        stops.append(f"- **Night** — no more calls from {hhmm(halt)}: {clean(halt.detail)}")
    for call in calls:
        if call.end is None:
            stops.append(f"- **{call.begin.folder}** — the {call.label} begun at {hhmm(call.begin)} "
                         "has no end; the next start recovers it")

    ready, pending = [], []
    for plan in plans:
        terminal = terminals.get(plan.folder)
        prefix = f"- **{plan.folder}** — "
        if stop_row(terminal):
            wave = f" in wave {terminal.subject}" if terminal.subject.isdecimal() else ""
            stops.append(f"{prefix}stopped at {hhmm(terminal)}{wave}: "
                         f"{clean(terminal.detail.removeprefix('stop '))}")
        if plan.error:
            stops.append(f"{prefix}{clean(plan.error)}")
        plan_pushes = [push for push in pushes.values() if push.folder == plan.folder]
        if plan_pushes or (terminal and terminal.event == "finish"):
            refs = dict.fromkeys([*plan.tips, *(push.subject for push in plan_pushes)])
            missing = [ref for ref in refs if push_status(plan, ref, pushes) == "not pushed tonight"]
            if missing:
                stops.append(f"{prefix}not pushed tonight: {', '.join(missing)}")
        for push in plan_pushes:
            if push.detail != "ok":
                stops.append(f"{prefix}push failed: {push.subject}: {clean(push.detail)}")
        parked_ids = {subject for folder, subject in parks if folder == plan.folder}
        for feature in plan.features:
            if feature.status == "parked":
                parked_ids.add(feature.id)
            if feature.status == "review" and feature.id not in parked_ids:
                ready.append(review_item(plan, feature, pushes))
        pending.append(did_not_start(plan, terminal, parked_ids,
                                     [call for call in calls if call.begin.folder == plan.folder]))

    if exit_code == 2:
        verdict = "stopped for safety"
    elif parked or stops or exit_code != 0:
        verdict = "needs attention"
    elif not plans:
        verdict = "the queue is empty"
    elif all(plan.folder in terminals and terminals[plan.folder].event == "finish"
             and terminals[plan.folder].detail == "review" for plan in plans):
        verdict = "all queued plans are ready for review"
    else:
        verdict = "needs attention"

    spent = sum(int(row.detail) for row in rows if row.event == "cost" and row.detail != "-")
    unknown = sum(row.event == "cost" and row.detail == "-" for row in rows)
    summary = "no calls"
    if calls:
        last_end = next((call.end for call in reversed(calls) if call.end), None)
        count = "1 call" if len(calls) == 1 else f"{len(calls)} calls"
        summary = f"{count}, {hhmm(calls[0].begin)}–{hhmm(last_end) if last_end else '—'}"
    costs = f"spent {money(spent)}"
    if budget is not None:
        costs += f" of ${budget}"
    if unknown:
        count = "1 call" if unknown == 1 else f"{unknown} calls"
        costs += f", {count} without a cost"

    table = []
    if calls:
        table.extend(["| Started | Ended | Plan | Call | Cost | Result |", "|---|---|---|---|---|---|"])
        for call in calls:
            cost = "—" if call.cost is None else "unknown" if call.cost.detail == "-" else money(int(call.cost.detail))
            cells = [hhmm(call.begin), hhmm(call.end) if call.end else "—",
                     f"`{call.begin.folder}`", call.label, cost, result(call)]
            table.append("| " + " | ".join(cell.replace("|", r"\|") for cell in cells) + " |")

    return "\n\n".join([
        f"# Night {night}: {verdict}",
        f"Window {window.replace('-', '–')} · {summary} · {costs} · exit {exit_code}",
        "## Needs you",
        "### Parked features",
        "\n".join(parked) or "Nothing.",
        "### Stops",
        "\n".join(stops) or "Nothing.",
        "## Ready for review",
        "\n\n".join(ready) or "Nothing.",
        "## Did not start",
        "\n".join(filter(None, pending)) or "Nothing.",
        "## Waves that ran",
        "\n".join(table) or "No call ran tonight.",
    ]) + "\n"


def write_report(path: Path, text: str) -> None:
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".night-report-", delete=False) as output:
            temporary = Path(output.name)
            output.write(text.encode("utf-8"))
            output.flush()
            os.fsync(output.fileno())
        try:
            os.chmod(temporary, 0o644)
        except OSError:
            pass
        os.replace(temporary, path)
        temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal", type=Path, required=True)
    parser.add_argument("--night", required=True)
    parser.add_argument("--window", required=True)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--exit", type=int, choices=(0, 1, 2), required=True)
    parser.add_argument("--budget")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--plan", nargs=2, metavar=("FOLDER", "SLUG"), action="append", default=[])
    parser.add_argument("--note", action="append", default=[])
    try:
        args = parser.parse_args(argv)
    except SystemExit as error:
        return error.code
    rows, error = read_journal(args.journal)
    plans = [read_plan(args.repo, folder, slug) for folder, slug in args.plan]
    report = render(args.night, args.window, args.exit, args.budget, plans, rows, error, args.note)
    try:
        if hasattr(sys.stdout, "buffer"):
            sys.stdout.buffer.write(report.encode("utf-8"))
            sys.stdout.buffer.flush()
        else:
            sys.stdout.write(report)
    except (OSError, ValueError) as error:
        print(f"report: cannot write stdout: {error}", file=sys.stderr)
        return 1
    if args.out is not None:
        try:
            write_report(args.out, report)
        except (OSError, ValueError) as error:
            print(f"report: cannot write {args.out}: {error}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
