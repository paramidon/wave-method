"""Validate and atomically persist the night journal, and select one action.

The driver's init detail identifies its repository and configuration. It can
compare that opaque detail with the current identity before admitting calls.
An end detail starting with "stop CODE" (optionally followed by a colon and
explanation) records a terminal plan even if a separate stop row is lost.
The shell exposes the original begin row in PENDING and encoded details in
PARKED, TERMINAL, HALT and INIT_DETAIL. INIT_BASE identifies the original
main tip. PENDING_COST is empty before a cost row, or its value once saved,
including a dash for an unknown cost. SPENT sums known microdollars.
"""

import datetime
import os
from pathlib import Path
import re
import sys
import tempfile


FOLDER = r"plans/[0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z0-9-]+(?:/plan-[1-9][0-9]*)?"
WAVE = r"[1-9][0-9]*"
FEATURE = r"F[1-9][0-9]*"
ENTRY = r"I[0-9]+"
TASK = r"[A-Z][A-Z0-9-]*"
OID = r"(?:[a-f0-9]{40}|[a-f0-9]{64})"
TOKEN = r"[a-zA-Z0-9][a-zA-Z0-9-]*"
STATUS = {"todo", "active", "review", "done", "problem", "failed", "dropped", "parked"}
COMPLETE = {"review", "done", "dropped"}
FINISHED = {"done", "problem", "dropped"}


def matches(pattern, value):
    return re.fullmatch(pattern, value) is not None


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Journal:
    def __init__(self, path):
        self.path = path
        self.tried = set()
        self.started = set()
        self.parked = {}
        self.terminal = {}
        self.spent = 0
        self.halt = ""
        self.pending = ""
        self.call = None
        self.cost_saved = None
        self.init = None

    def read(self):
        try:
            data = self.path.read_bytes()
        except FileNotFoundError:
            return b""
        require(data.endswith(b"\n"), "empty or truncated journal")
        for line in data[:-1].decode("utf-8").split("\n"):
            self.apply(line)
        return data

    def apply(self, line):
        fields = line.split("\t")
        require(len(fields) == 7 and all(fields) and not any(c in line for c in "\x00\r\n"),
                "expected seven nonempty journal fields")
        version, epoch, event, folder, subject, base, detail = fields
        require(version == "v1" and matches(r"[0-9]+", epoch), "invalid journal version or epoch")
        require(not re.search(r"%(?!09|0D|0A|25)", detail), "invalid detail escape")
        require(matches(OID, base) or base == "-", "invalid base OID")
        if event == "init":
            require(self.init is None and folder == "-" and base != "-" and detail != "-",
                    "invalid init")
            night = datetime.date.fromisoformat(subject)
            require(str(night) == subject and self.path.name == f"{subject}.tsv",
                    "foreign journal night")
            self.init = (base, detail)
            return

        require(self.init is not None, "journal must start with init")
        if event == "halt":
            require(folder == subject == base == "-" and detail != "-", "invalid halt")
            self.halt = detail
            return
        require(matches(FOLDER, folder), "invalid journal folder")
        key = (folder, subject)
        if event in {"begin-wave", "begin-replan"}:
            kind = event[6:]
            subject_pattern = WAVE if kind == "wave" else FEATURE
            require(matches(subject_pattern, subject) and base != "-", "invalid begin")
            require(not self.pending and not self.halt and folder not in self.terminal,
                    "begin after a pending call, halt or terminal decision")
            if kind == "replan":
                require(key not in self.tried and key not in self.parked, "re-plan already consumed")
                self.tried.add(key)
            else:
                require(key not in self.started, "wave already consumed")
                self.started.add(key)
            self.pending = line
            self.call = (kind, folder, subject, base)
            self.cost_saved = None
        elif event == "cost":
            require(self.call is not None and self.call[1:] == (folder, subject, base)
                    and self.cost_saved is None, "unexpected cost")
            require(detail == "-" or matches(r"[0-9]+", detail), "invalid cost")
            if detail != "-":
                self.spent += int(detail)
            self.cost_saved = detail
        elif event in {"end-wave", "end-replan"}:
            require(self.call == (event[4:], folder, subject, base), "end without matching begin")
            if re.match(rf"stop {TOKEN}(?:\b|$)", detail):
                self.terminal[folder] = detail
            self.call = None
            self.pending = ""
        elif event == "park":
            require(matches(FEATURE, subject) and base != "-" and detail != "-", "invalid park")
            self.parked[key] = detail
        elif event in {"stop", "finish", "skip"}:
            require((matches(WAVE, subject) or subject == "-") and detail != "-", "invalid terminal event")
            require(self.call is None or self.call[1] != folder, "terminal event before matching end")
            self.terminal[folder] = detail
        elif event == "push":
            require(matches(r"refs/(?:heads|tags)/[a-zA-Z0-9_/.-]+", subject)
                    and base != "-" and detail != "-", "invalid push")
        else:
            raise ValueError(f"unknown journal event {event}")

    def snapshot(self):
        if self.init is not None:
            print("init", *self.init, sep="\t")
        for folder, feature in sorted(self.tried):
            print("tried", f"{folder},{feature}", "-", sep="\t")
        for (folder, feature), reason in self.parked.items():
            print("parked", f"{folder},{feature}", reason, sep="\t")
        for folder, reason in self.terminal.items():
            print("terminal", folder, reason, sep="\t")
        print("spent", self.spent, "-", sep="\t")
        if self.halt:
            print("halt", "-", self.halt, sep="\t")
        if self.pending:
            print("pending", "-", self.pending, sep="\t")
            if self.cost_saved is not None:
                print("pending-cost", self.cost_saved, "-", sep="\t")


def append(path, existing, row):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".journal-", delete=False) as output:
            temporary = Path(output.name)
            output.write(existing)
            output.write(row)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
        temporary = None
        parent = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(parent)
        finally:
            os.close(parent)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def outcome():
    shapes = {"plan": 2, "wave": 4, "feature": 4, "task": 5, "entry": 4, "next": 2}
    records = {kind: {} for kind in shapes}
    contents = sys.stdin.buffer.read().decode("utf-8").removesuffix("\n")
    rows = contents.removesuffix("\n").split("\n")
    require(len(rows) >= 2 and rows[0].startswith("plan\t") and rows[-1].startswith("next\t"),
            "expected plan and final next")
    for line in rows:
        kind, *fields = line.split("\t")
        require(kind in shapes and len(fields) == shapes[kind] - 1 and all(fields) and "\x00" not in line,
                "invalid outcome row")
        subject, *rest = fields
        require(subject not in records[kind], "duplicate outcome row")
        records[kind][subject] = rest
    require(len(records["plan"]) == len(records["next"]) == 1, "duplicate plan or next")
    require(matches(TOKEN, next(iter(records["plan"]))) or "-" in records["plan"], "invalid plan slug")
    waves, features = records["wave"], records["feature"]
    for wave, (status, stop) in waves.items():
        require(matches(WAVE, wave) and status in STATUS and (stop == "-" or matches(TOKEN, stop)),
                "invalid wave")
    for feature, (status, _) in features.items():
        require(matches(FEATURE, feature) and status in STATUS, "invalid feature")
    for task, (feature, wave, status) in records["task"].items():
        require(matches(TASK, task) and feature in features and wave in waves and status in STATUS,
                "invalid task")
    for entry, (status, owners) in records["entry"].items():
        owner_list = owners.split(",") if owners != "-" else []
        require(matches(ENTRY, entry) and status in {"open", "planned"}
                and set(owner_list) <= features.keys() and len(owner_list) == len(set(owner_list)),
                "invalid entry")
    upcoming = next(iter(records["next"]))
    require(upcoming == "-" or upcoming in waves and waves[upcoming][0] in {"todo", "failed"},
            "invalid next wave")
    return records


def numeric(identifier):
    return int(identifier[1:])


def choose(journal, folder, path):
    if folder in journal.terminal:
        return "stop", "-", journal.terminal[folder]
    if journal.pending or journal.halt:
        return "stop", "-", "pending-call" if journal.pending else "halted"
    try:
        records = outcome()
    except (OSError, ValueError) as error:
        print(f"Outcome {path}: {error}", file=sys.stderr)
        return "stop", "-", "malformed-outcome"

    features = records["feature"]
    parked = {feature for feature, (status, _) in features.items() if status == "parked"}
    parked.update(feature for (owner, feature) in journal.parked if owner == folder)
    for wave, (status, stop) in records["wave"].items():
        if status == "active":
            return "stop", wave, "wave-running"
        if stop != "-" and status not in FINISHED:
            return "stop", wave, stop
        if status == "failed":
            unfinished = {feature for feature, number, task_status in records["task"].values()
                          if number == wave and task_status not in FINISHED}
            if not unfinished or unfinished - parked:
                return "stop", wave, "wave-failed"

    opened = {}
    for entry, (status, owners) in records["entry"].items():
        if status == "planned":
            continue
        owner_list = owners.split(",")
        wave = next(iter(records["next"]))
        if owners == "-":
            return "stop", wave, f"unowned-entry {entry}"
        if len(owner_list) != 1:
            if set(owner_list) - parked:
                return "stop", wave, f"shared-entry {entry}"
            continue
        if owners not in parked:
            opened.setdefault(owners, []).append(entry)
    if opened:
        owner = min(opened, key=numeric)
        action = "park" if (folder, owner) in journal.tried else "replan"
        return action, owner, ",".join(sorted(opened[owner], key=numeric))

    upcoming = next(iter(records["next"]))
    if upcoming != "-":
        if (folder, upcoming) in journal.started:
            return "stop", upcoming, "wave-already-attempted"
        return "wave", upcoming, ",".join(sorted(parked, key=numeric)) or "-"
    if any(status not in COMPLETE and feature not in parked
           for feature, (status, _) in features.items()):
        return "stop", "-", "incomplete"
    return "finish", "-", "parked" if parked else "review"


def main():
    action, state, *args = sys.argv[1:]
    journal = Journal(Path(state))
    try:
        existing = journal.read()
        if action == "append":
            row = sys.stdin.buffer.read()
            require(row.endswith(b"\n"), "missing record terminator")
            journal.apply(row[:-1].decode("utf-8"))
            append(journal.path, existing, row)
        if action == "choose":
            folder, path = args
            require(matches(FOLDER, folder), "invalid selection folder")
            print(*choose(journal, folder, Path(path)), sep="\t")
        else:
            journal.snapshot()
    except (OSError, ValueError) as error:
        print(f"Journal {state}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
