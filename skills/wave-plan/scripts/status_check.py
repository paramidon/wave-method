"""Check one wave plan, report its outcome, gate a wave, or check a re-plan.

    status_check.py <plan folder>
    status_check.py <plan folder> --outcome [--park FEATURE ...]
    status_check.py <plan folder> --gate N [--park FEATURE ...]
    status_check.py <plan folder> --replan FEATURE --base COMMIT [--max-tasks N]
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

MARK = re.compile(r"⬜|🔄|👀|✅|⚠️|❌|➖|⏸️?")
STATUS_WORDS = {
    "⬜": "todo", "🔄": "active", "👀": "review", "✅": "done",
    "⚠️": "problem", "❌": "failed", "➖": "dropped", "⏸": "parked",
}
RUNNABLE = ("⬜", "❌")
FINISHED = ("✅", "⚠️", "➖")
ENTRY = re.compile(r"^- \*\*\[(I\d+) · ([^\]]*)\]")
COLUMNS = {
    "Features": ("ID", "Status", "Merged"),
    "Waves": ("Wave", "Status"),
    "Tasks": ("ID", "Status"),
}


def cells(line):
    values = re.split(r"(?<!\\)\|", line)[1:]
    if values and not values[-1].strip():
        values.pop()
    return [cell.strip() for cell in values]


def mark(cell):
    match = MARK.search(cell)
    if not match:
        return ""
    status = match.group()
    return "⏸" if status.startswith("⏸") else status


def tables(lines, report):
    result = {}
    for name, required in COLUMNS.items():
        heading = next((i for i, line in enumerate(lines)
                        if line.strip() == "## " + name), None)
        if heading is None:
            raise ValueError("required table missing: " + name)
        start = heading + 1
        while start < len(lines) and not lines[start].startswith("|"):
            if lines[start].startswith("#"):
                raise ValueError("required table missing: " + name)
            start += 1
        if start + 1 >= len(lines):
            raise ValueError("required table missing: " + name)
        header = cells(lines[start])
        separator = cells(lines[start + 1])
        if (not all(column in header for column in required)
                or len(separator) != len(header)
                or not all(re.fullmatch(r":?-+:?", cell) for cell in separator)):
            raise ValueError("invalid table header or separator: " + name)
        rows = []
        for index in range(start + 2, len(lines)):
            if not lines[index].startswith("|"):
                break
            values = cells(lines[index])
            if len(values) != len(header):
                report(index + 1, "row-cells",
                       f"{name}: expected {len(header)} cells, found {len(values)}")
                continue
            rows.append((index + 1, dict(zip(header, values))))
        result[name] = rows
    return result


def problems(lines):
    entries = {}
    starts = [(i, ENTRY.match(line)) for i, line in enumerate(lines) if ENTRY.match(line)]
    for position, (index, match) in enumerate(starts):
        end = starts[position + 1][0] if position + 1 < len(starts) else len(lines)
        text = "\n".join(lines[index:end])
        status = text.rsplit("status:", 1)[1].strip() if "status:" in text else ""
        items = set(re.findall(r"\b(wave|task|feature)\s+([\w-]+)", match[2]))
        for tasks in re.findall(r"→\s+tasks?\s+([\w-]+(?:\s*,\s*[\w-]+)*)", status):
            items.update(("task", task.strip()) for task in tasks.split(","))
        entries[match[1]] = (index + 1, status.startswith(("open", "→")), items, status.startswith("→"))
    return entries


def task_features(parsed):
    return {row["ID"]: row["Feature"] for _, row in parsed["Tasks"] if row.get("Feature")}


def entry_features(items, task_feature):
    features = {item for kind, item in items if kind == "feature"}
    features.update(task_feature[item] for kind, item in items
                    if kind == "task" and item in task_feature)
    return features


def parked(parsed, park):
    return {row["ID"] for _, row in parsed["Features"] if mark(row["Status"]) == "⏸"}.union(park)


def wave_lines(folder, wave):
    filename = wave.get("File", "").strip("`")
    if not filename and wave["Wave"].isdecimal():
        filename = f'waves/w{int(wave["Wave"]):02d}.md'
    if filename:
        try:
            return (folder / filename).read_text(encoding="utf-8").splitlines()
        except FileNotFoundError:
            pass
    return []


def wave_stop(lines):
    if "## Execution" not in lines:
        return "-"
    last = ""
    for line in lines[lines.index("## Execution") + 1:]:
        if line.startswith("## "):
            break
        if line.strip() and not line.startswith(("Merged ", "Rejected ")):
            last = line
    stop = re.match(r"Stop (\S+):", last)
    if stop:
        return stop[1]
    if last.startswith("Waiting: task mode"):
        return "task-mode"
    return "-"


def wave_dependencies(lines):
    start = next((i for i, line in enumerate(lines) if line.startswith("Depends on:")), None)
    if start is None:
        return []
    features = []
    for line in lines[start:]:
        if not line.strip() or line.lstrip().startswith("#"):
            break
        features.extend(re.findall(r"\b(F\d+) merged\b", line))
    return list(dict.fromkeys(features))


def merged_feature(cell):
    return mark(cell) == "✅" and re.search(r"✅\s+merged\b", cell) is not None


def read_plan(folder, report):
    readme = folder / "README.md"
    if not folder.is_dir() or not readme.is_file():
        raise ValueError("plan folder or README is missing")
    text = readme.read_text(encoding="utf-8")
    parsed = tables(text.splitlines(), report)
    problem_file = folder / "problems.md"
    lines = problem_file.read_text(encoding="utf-8").splitlines() if problem_file.exists() else []
    return text, parsed, lines


def check(folder):
    readme = folder / "README.md"
    problem_file = folder / "problems.md"
    violations = []

    def report(file, line, rule, detail):
        violations.append(f"{file}:{line}: {rule}: {detail}")

    try:
        _, parsed, lines = read_plan(folder, lambda line, rule, detail: report(readme, line, rule, detail))
    except (OSError, UnicodeError, ValueError) as error:
        print(f"{readme}:1: {error}", file=sys.stderr)
        return 2
    entries = problems(lines)
    parked_features = parked(parsed, ())
    items = {}
    for name, kind, key in (("Features", "feature", "ID"),
                            ("Waves", "wave", "Wave"), ("Tasks", "task", "ID")):
        for line, row in parsed[name]:
            cell = row["Status"]
            status = mark(cell)
            item = f"{kind} {row[key]}"
            items[kind, row[key]] = status
            waiting = row.get("Waiting for", "")
            parked_feature = kind == "feature" and status == "⏸"
            if status in ("⚠️", "❌") or parked_feature:
                ids = re.findall(r"I\d+", waiting if parked_feature else cell)
                closed = [entry for entry in ids if entry not in entries or not entries[entry][1]]
                has_open = len(closed) < len(ids)
                if parked_feature:
                    if not waiting.startswith("morning") or not has_open:
                        report(readme, line, "parked-fields",
                               item + ' needs Waiting for "morning — <open entry IDs>"')
                elif not has_open and not (kind == "wave" and status == "❌" and "re-run" in cell):
                    report(readme, line, "red-without-entry", item + " names no open entry")
                if closed:
                    report(readme, line, "entry-names-closed",
                           item + " names closed or missing " + ", ".join(closed))
            if kind == "feature":
                merged = merged_feature(cell)
                if merged and (waiting or not row["Merged"]):
                    report(readme, line, "merged-fields",
                           item + " needs empty Waiting for and non-empty Merged")
                if not merged and row["Merged"]:
                    report(readme, line, "merged-fields",
                           item + " is not ✅ merged but has a Merged hash")
                if not merged and status != "➖" and "Waiting for" in row and not waiting:
                    report(readme, line, "waiting-missing", item + " has empty Waiting for")
            if kind == "task" and status == "⏸" and "Feature" in row and row["Feature"] not in parked_features:
                report(readme, line, "parked-task", item + f' is ⏸ but feature {row["Feature"]} is not ⏸ parked')
    for entry, (line, opened, concerned, _) in entries.items():
        if opened and concerned and all(items.get(item) in ("✅", "👀", "➖") for item in concerned):
            report(problem_file, line, "entry-all-done", entry + " concerns only completed items")
    next_ids = [(i + 1, int(match[1])) for i, line in enumerate(lines)
                if (match := re.search(r"Next ID:\s*I(\d+)", line))]
    if entries and (not next_ids or next_ids[-1][1] <= max(int(entry[1:]) for entry in entries)):
        report(problem_file, next_ids[-1][0] if next_ids else 1, "next-id",
               "Next ID must exceed every entry ID")
    for violation in violations:
        print(violation)
    return 1 if violations else 0


def status_word(cell):
    return STATUS_WORDS.get(mark(cell), "-")


def runnable_tasks(parsed, wave, parked_features):
    return [row for _, row in parsed["Tasks"]
            if row.get("Wave") == wave and mark(row["Status"]) in RUNNABLE
            and row.get("Feature") not in parked_features]


def outcome(folder, text, parsed, entries, park):
    def fields(*values):
        return "\t".join(value.replace("\t", " ") if value else "-" for value in values)

    parked_features = parked(parsed, park)
    task_feature = task_features(parsed)
    slug = re.search(r"slug:\s*`?([A-Za-z0-9-]+)`?", text)
    lines = [fields("plan", slug[1] if slug else "-")]
    for _, row in parsed["Waves"]:
        lines.append(fields("wave", row["Wave"], status_word(row["Status"]),
                            wave_stop(wave_lines(folder, row))))
    for _, row in parsed["Features"]:
        lines.append(fields("feature", row["ID"], status_word(row["Status"]), row.get("Waiting for")))
    for _, row in parsed["Tasks"]:
        lines.append(fields("task", row["ID"], row.get("Feature"), row.get("Wave"),
                            status_word(row["Status"])))
    for entry, (_, opened, items, planned) in entries.items():
        if opened:
            features = ",".join(sorted(entry_features(items, task_feature)))
            lines.append(fields("entry", entry, "planned" if planned else "open", features))
    next_wave = next((row["Wave"] for _, row in parsed["Waves"]
                      if mark(row["Status"]) in RUNNABLE
                      and runnable_tasks(parsed, row["Wave"], parked_features)), "-")
    lines.append(fields("next", next_wave))
    print("\n".join(lines))
    return 0


def gate(folder, parsed, entries, number, park):
    waves = [row for _, row in parsed["Waves"]]
    end = next((i for i, row in enumerate(waves) if row["Wave"] == number), None)
    if end is None:
        raise ValueError(f"wave {number} is not in Waves")
    wave = waves[end]
    parked_features = parked(parsed, park)
    runnable = runnable_tasks(parsed, number, parked_features)
    failures = []
    for row in waves:
        if mark(row["Status"]) == "🔄":
            failures.append(("wave-running", f'wave {row["Wave"]} is running'))
    if mark(wave["Status"]) not in RUNNABLE:
        failures.append(("nothing-to-run", f'wave {number} is {status_word(wave["Status"])}'))
    elif not runnable:
        failures.append(("nothing-to-run", f"wave {number} has no task to run"))
    for row in waves[:end]:
        if mark(row["Status"]) in FINISHED:
            continue
        earlier = row["Wave"]
        unfinished = [task for _, task in parsed["Tasks"]
                      if task.get("Wave") == earlier and mark(task["Status"]) not in FINISHED]
        outside = [task["ID"] for task in unfinished if task.get("Feature") not in parked_features]
        if outside:
            failures.append(("earlier-wave-open", f"wave {earlier}: " + ", ".join(outside)))
        elif not unfinished:
            failures.append(("earlier-wave-open", f'wave {earlier} is {status_word(row["Status"])}'))
    features = {row["ID"]: row["Status"] for _, row in parsed["Features"]}
    for feature in wave_dependencies(wave_lines(folder, wave)):
        if feature not in features:
            failures.append(("feature-unmerged", f"{feature} is missing"))
        elif mark(features[feature]) != "✅" or not re.search(r"\bmerged\b", features[feature]):
            failures.append(("feature-unmerged", f"{feature} is {status_word(features[feature])}"))
    task_feature = task_features(parsed)
    runnable_features = {row.get("Feature") for row in runnable}
    for entry, (_, opened, items, planned) in entries.items():
        if not opened or planned:
            continue
        concerned = entry_features(items, task_feature)
        affected = concerned & runnable_features
        if affected:
            failures.append(("open-problems", f'{entry} ({", ".join(sorted(affected))})'))
        elif not concerned and ("wave", number) in items:
            failures.append(("open-problems", f"{entry} (wave {number})"))
    if failures:
        for code, detail in failures:
            print(f"stop\t{code}\t{detail}")
        return 1
    print("ok")
    return 0


def entry_blocks(lines):
    starts = [(i, match[1]) for i, line in enumerate(lines)
              if (match := ENTRY.match(line))]
    ends = [start for start, _ in starts[1:]] + [len(lines)]
    return {entry: "\n".join(lines[start:end]).rstrip()
            for (start, entry), end in zip(starts, ends)}


def replan_git(folder, *args):
    return subprocess.run(["git", "-C", str(folder), *args], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def replan_base_files(folder, base):
    paths = replan_git(folder, "ls-tree", "-rz", "--name-only", base, "--", ".")
    if not paths:
        raise ValueError("empty plan folder")
    return {path: replan_git(folder, "show", f"{base}:./{path}").decode("utf-8").replace("\r\n", "\n")
            for path in paths.decode("utf-8").rstrip("\0").split("\0")}


def replan(folder, feature, base, max_tasks):
    try:
        old_files = replan_base_files(folder, base)
    except (OSError, ValueError, subprocess.CalledProcessError):
        print(f"status_check.py: cannot read the plan folder at {base}", file=sys.stderr)
        return 2

    def parse(files):
        return tables(files.get("README.md", "").splitlines(), lambda *args: None)

    try:
        old = parse(old_files)
        files = {path.relative_to(folder).as_posix(): path.read_bytes().decode("utf-8").replace("\r\n", "\n")
                 for path in folder.rglob("*") if path.is_file()}
        current = parse(files)
    except (OSError, ValueError) as error:
        print(f"status_check.py: {error}", file=sys.stderr)
        return 2

    def rows(plan, table, key="ID"):
        return {row[key]: row for _, row in plan[table]}

    def wave_number(cell):
        try:
            return int(cell)
        except ValueError:
            return None

    def is_new_wave(cell):
        number = wave_number(cell)
        return number is not None and number > last

    old_features = rows(old, "Features")
    if feature not in old_features:
        print(f"status_check.py: {feature} is not in the plan at {base}", file=sys.stderr)
        return 2

    features = rows(current, "Features")
    old_tasks = rows(old, "Tasks")
    tasks = rows(current, "Tasks")
    old_waves = rows(old, "Waves", "Wave")
    waves = rows(current, "Waves", "Wave")
    last = max((number for cell in old_waves if (number := wave_number(cell)) is not None), default=0)
    violations = []
    other = "replan-other-feature"
    own = "replan-feature"

    def report(rule, detail):
        violations.append(f"{rule}: {detail}")

    def changed_columns(before, after):
        return [column for column in dict.fromkeys((*before, *after))
                if column != "Status" and before.get(column) != after.get(column)]

    for name, row in old_features.items():
        if name != feature:
            if name not in features:
                report(other, f"feature {name} row removed")
            elif row != features[name]:
                report(other, f"feature {name} row changed")
    for name in features:
        if name not in old_features:
            report(other, f"new feature {name}")
    if feature not in features:
        report(own, f"feature {feature} row removed")

    for name, row in old_tasks.items():
        if row.get("Feature") != feature:
            if name not in tasks:
                report(other, f"task {name} removed")
            elif row != tasks[name]:
                report(other, f"task {name} changed")
    moved = 0
    for name, row in old_tasks.items():
        if row.get("Feature") != feature:
            continue
        if name not in tasks:
            report(own, f"task {name} removed")
            continue
        columns = changed_columns(row, tasks[name])
        if columns:
            report(own, f"task {name} changed in {columns[0]}")
        if mark(row["Status"]) in ("⬜", "⏸") and mark(tasks[name]["Status"]) == "➖":
            moved += 1

    new_tasks = {name: row for name, row in tasks.items() if name not in old_tasks}
    for name, row in new_tasks.items():
        owner = row.get("Feature", "")
        if owner != feature:
            report(other, f"new task {name} of {owner}")
    new = 0
    for name, row in new_tasks.items():
        if row.get("Feature") != feature:
            continue
        new += 1
        number = row.get("Wave", "")
        if not is_new_wave(number):
            report(own, f"new task {name} is in wave {number}, which is not after the last wave {last}")
    if new - moved > max_tasks:
        report("replan-task-count", f"{feature} adds {new - moved} tasks ({new} new, {moved} moved), limit {max_tasks}")

    wave_rule = "replan-wave"
    for number, row in old_waves.items():
        if number not in waves:
            report(wave_rule, f"wave {number} row removed")
        elif changed_columns(row, waves[number]):
            report(wave_rule, f"wave {number} row changed")
        elif row["Status"] != (status := waves[number]["Status"]) and mark(status) != "➖":
            report(wave_rule, f"wave {number} status changed to {status}")
    for number in waves:
        if number not in old_waves and not is_new_wave(number):
            report(wave_rule, f"new wave {number} is not after the last wave {last}")

    def check_file(path, rule):
        if path not in files:
            report(rule, f"{path} removed")
        elif old_files[path] != files[path]:
            report(rule, f"{path} changed")

    for path in sorted(old_files):
        if path.startswith("waves/"):
            check_file(path, wave_rule)
    wave_file = re.compile(r"waves/w([0-9]+)\.md")
    new_files = sorted(files.keys() - old_files.keys())
    for path in new_files:
        match = wave_file.fullmatch(path)
        if match and int(match[1]) <= last:
            report(wave_rule, f"new {path} is not after the last wave {last}")

    file_rule = "replan-file"
    lite = "solutions/lite.md"
    if lite in old_files:
        if lite not in files:
            report(file_rule, f"{lite} removed")
        elif not files[lite].startswith(old_files[lite]):
            report(file_rule, f"{lite} changed before its end")
    for path in sorted(old_files):
        if path not in ("README.md", "problems.md", "history.md", lite) and not path.startswith("waves/"):
            check_file(path, file_rule)
    for path in new_files:
        if (path not in ("history.md", "problems.md") and not wave_file.fullmatch(path)
                and not (path.startswith("solutions/") and path.endswith(".md"))):
            report(file_rule, f"new file {path}")

    def problem_entries(side, plan):
        lines = side.get("problems.md", "").splitlines()
        blocks = entry_blocks([line for line in lines if not re.fullmatch(r"Next ID:\s*I\d+\s*", line)])
        owners = task_features(plan)
        affected = {name for name, (_, _, items, _) in problems(lines).items()
                    if feature in entry_features(items, owners)}
        return blocks, affected

    old_entries, old_affected = problem_entries(old_files, old)
    entries, affected = problem_entries(files, current)
    for name, block in old_entries.items():
        if name not in old_affected:
            if name not in entries:
                report(other, f"entry {name} removed")
            elif block != entries[name]:
                report(other, f"entry {name} changed")
    for name in entries:
        if name not in old_entries and name not in affected:
            report(other, f"new entry {name}")

    for violation in violations:
        print(violation)
    return 1 if violations else 0


def main():
    for stream in (sys.stdout, sys.stderr):
        if stream.encoding != "utf-8":
            stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(prog="status_check.py")
    parser.add_argument("folder", type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--outcome", action="store_true")
    modes.add_argument("--gate", type=int, metavar="N")
    modes.add_argument("--replan", metavar="FEATURE")
    parser.add_argument("--park", nargs="+", metavar="FEATURE")
    parser.add_argument("--base", metavar="COMMIT")
    parser.add_argument("--max-tasks", type=int, metavar="N")
    args = parser.parse_args()

    if args.park and not (args.outcome or args.gate is not None):
        parser.error("--park requires --outcome or --gate")
    if args.replan is not None:
        if args.base is None:
            parser.error("--replan requires --base")
        return replan(args.folder, args.replan, args.base,
                      3 if args.max_tasks is None else args.max_tasks)
    if args.base is not None or args.max_tasks is not None:
        parser.error("--base and --max-tasks require --replan")
    if not args.outcome and args.gate is None:
        return check(args.folder)

    park = [feature.strip() for value in args.park or [] for feature in value.split(",")]
    try:
        text, parsed, lines = read_plan(args.folder, lambda line, rule, detail: None)
        entries = problems(lines)
        if args.outcome:
            return outcome(args.folder, text, parsed, entries, park)
        return gate(args.folder, parsed, entries, str(args.gate), park)
    except (OSError, UnicodeError, ValueError) as error:
        print(f'{args.folder / "README.md"}:1: {error}', file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
