"""Drive the night entry point against local repositories and scripted doubles."""

from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

from support import ROOT, RepoCase


ROOT_USER = getattr(os, "geteuid", lambda: 1)() == 0

# Answers the preflight like a supported CLI and hands every call to the scripted fake.
CLAUDE = """#!{python}
import os, subprocess, sys, time
from pathlib import Path
args = sys.argv[1:]
if "-p" not in args and "--version" in args:
    print("2.1.326 (Claude Code)")
    sys.exit()
if "--help" in args:
    print("--print --output-format --permission-mode --model --max-budget-usd "
          "--plugin-dir --setting-sources --strict-mcp-config --settings --add-dir")
    sys.exit()
if sys.stdin.read():
    sys.exit("stdin must be at its end")
for descriptor in os.listdir("/proc/self/fd"):
    try:
        target = os.readlink("/proc/self/fd/" + descriptor)
    except OSError:
        continue
    if target == {lock!r}:
        sys.exit("the lock descriptor reached the session")
pids = Path({pids!r})
with pids.open("a") as log:
    print(os.getpid(), file=log)
code = subprocess.run([{fake!r}, *args]).returncode
hold = pids.with_name("hold")
if hold.exists() and int(hold.read_text()) == len(pids.read_text().split()):
    pids.with_name("held").touch()
    time.sleep(120)
sys.exit(code)
"""

# Runs the inner command in place. test_session covers containment with real mounts.
BWRAP = """#!{python}
import json, os, sys
args = sys.argv[1:]
with open({log!r}, "a", encoding="utf-8") as log:
    log.write(json.dumps(args) + "\\n")
if os.path.exists({refuse!r}):
    sys.exit("bwrap: creating a new namespace failed")
inner = args[args.index("--") + 1:]
if inner[:2] == ["bash", "-c"] and ".wave-probe." in inner[2]:
    sys.exit()
os.chdir(args[args.index("--chdir") + 1])
os.execvp(inner[0], inner)
"""


def edit(text, row, old, new):
    """Replace part of the only table row that starts with row."""
    lines = text.split("\n")
    [index] = [number for number, line in enumerate(lines) if line.startswith(row)]
    assert old in lines[index], lines[index]
    lines[index] = lines[index].replace(old, new, 1)
    return "\n".join(lines)


def ready(text, wave):
    """A seeded wave has finished and its feature waits for review."""
    task = chr(ord("A") + wave - 1)
    text = edit(text, f"| {wave} | `", "⬜", "✅")
    text = edit(text, f"| {task} |", "⬜", "✅")
    return edit(text, f"| F{wave} |", f"| ⬜ | wave {wave} |", "| 👀 review | review |")


def failed(text, entry):
    """Wave 1 has finished with an open entry on F1."""
    text = edit(text, "| 1 | `", "⬜", f"⚠️ {entry}")
    text = edit(text, "| A |", "⬜", f"⚠️ {entry}")
    return edit(text, "| F1 |", "| ⬜ | wave 1 |", f"| ⚠️ {entry} | {entry} |")


def replanned(text, entry, tasks):
    """A re-plan has appended wave 3 with fix tasks of F1."""
    text = edit(text, "| F1 |", f"| ⚠️ {entry} | {entry} |", f"| ⚠️ {entry} | wave 3 |")
    text = text.replace("\n\n## Tasks\n", f"\n| 3 | `waves/w03.md` | {', '.join(tasks)} | ⬜ |\n\n## Tasks\n")
    return text + "".join(f"| {task} | `fix-{task.lower()}` | F1 | 3 | low | ⬜ |\n" for task in tasks)


def fixed(text, entry):
    """The fix in wave 3 has closed the entry."""
    text = edit(text, "| 3 | `", "⬜", "✅")
    text = edit(text, "| C |", "⬜", "✅")
    text = edit(text, "| 1 | `", f"⚠️ {entry}", "✅")
    text = edit(text, "| A |", f"⚠️ {entry}", "✅")
    return edit(text, "| F1 |", f"| ⚠️ {entry} | wave 3 |", "| 👀 review | review |")


def problem_log(*entries):
    rows = "".join(
        f"- **[{name} · {items}] check fails** — where: `a.txt:1`; expected / got; "
        f"proposal: fix; status: {status}\n"
        for name, items, status in entries
    )
    return "# Open problems\nNext ID: I9\n\n" + rows


def fix_wave(tasks):
    rows = "".join(
        f"| {task} | `fix-{task.lower()}` | F1 | low | P1 | — | — | `fix-{task.lower()}.txt` |\n"
        for task in tasks
    )
    return ("# Wave 3\n\n## Tasks\n\n"
            "| ID | Slug | Feature | Complexity | P | After | Needs | Files |\n"
            "|---|---|---|---|---|---|---|---|\n"
            f"{rows}\nDepends on: nothing.\n\n## Execution\n")


def run_prompt(folder, wave, park=""):
    return f"/wave-method:wave-run {folder} {wave} unattended" + (f" park {park}" if park else "")


def replan_prompt(folder, feature):
    return f"/wave-method:wave-plan {folder} replan {feature} unattended max 3"


def step(prompt, writes=None, **outcome):
    return {"expect": prompt, "writes": writes or {}, **outcome}


def descendants(root):
    parents = {}
    for stat in Path("/proc").glob("[0-9]*/stat"):
        try:
            text = stat.read_text()
        except OSError:
            continue
        parents[int(text.split(" ", 1)[0])] = int(text.rsplit(") ", 1)[1].split()[1])
    found = [root]
    for pid in found:
        found.extend(child for child, parent in parents.items() if parent == pid)
    return found


@unittest.skipIf(ROOT_USER, "the session boundary refuses root")
class DriverTests(RepoCase):
    def setUp(self):
        # The session boundary refuses trees under /tmp, which it replaces with a private one.
        previous = tempfile.tempdir
        tempfile.tempdir = "/var/tmp"
        try:
            super().setUp()
        finally:
            tempfile.tempdir = previous
        self.refuse = self.wt / "bwrap.refuse"
        fake = self.bin / "claude.scripted"
        (self.bin / "claude").rename(fake)
        python = sys.executable
        self.executable("claude", CLAUDE.format(
            python=python, pids=str(self.wt / "pids"), fake=str(fake), lock=str(self.repo / ".git")))
        self.executable("bwrap", BWRAP.format(python=python, log=str(self.bwrap_calls), refuse=str(self.refuse)))
        self.executable("python", f"#!/bin/sh\nexec {shlex.quote(python)} \"$@\"\n")
        self.executable("socat", "#!/bin/sh\nprintf 'socat test double\\n'\n")
        self.window(-1, -2)

    def executable(self, name, contents):
        path = self.bin / name
        path.write_text(contents, encoding="utf-8")
        path.chmod(0o755)

    def configure(self, **values):
        lines = self.conf.read_text(encoding="utf-8").splitlines()
        for key, value in values.items():
            [index] = [number for number, line in enumerate(lines) if line.startswith(key + "=")]
            lines[index] = f"{key}={value}"
        self.conf.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def window(self, start, end):
        """Set the window in hours from now, so that no test depends on the time of day."""
        now = datetime.now()
        self.configure(START=f"{now + timedelta(hours=start):%H:%M}",
                       END=f"{now + timedelta(hours=end):%H:%M}")

    def plan(self, slug, features=1):
        folder = self.seed(slug, features)
        # The driver reads each queued plan on main first; seed commits it on the tracking branch.
        self.git("merge", "--ff-only", f"plan/{slug}")
        self.git("push", "origin", "main")
        for number in range(1, features + 1):
            self.git("branch", f"feat/{slug}/F{number}-feature-{number}", "main")
        return folder

    def read(self, slug, folder, name="README.md"):
        return (self.wt / f"{slug}-plan" / folder / name).read_text(encoding="utf-8")

    def argv(self):
        return [json.loads(line)["argv"] for line in self.calls.read_text(encoding="utf-8").splitlines()]

    def prompts(self):
        return [argv[1] for argv in self.argv()]

    def journal(self):
        """Rows as event, folder, subject, base and detail."""
        [state] = self.state_dir.glob("*.tsv")
        return [line.split("\t")[2:] for line in state.read_text(encoding="utf-8").splitlines()]

    def rows(self, event, folder=None):
        return [row for row in self.journal() if row[0] == event and folder in (None, row[1])]

    def assert_exit(self, result, code):
        self.assertEqual(result.returncode, code, result.stderr)

    def tip(self, ref, cwd=None):
        return self.git("rev-parse", ref, cwd=cwd)

    def assert_published(self, *refs):
        for ref in refs:
            self.assertEqual(self.tip(ref, self.origin), self.tip(ref), ref)

    def assert_main(self, expected):
        self.assertEqual(self.tip("main"), expected)
        self.assertEqual(self.tip("main", self.origin), expected)

    def assert_no_survivors(self):
        def survivors():
            found = []
            for command in Path("/proc").glob("[0-9]*/cmdline"):
                try:
                    data = command.read_bytes()
                except OSError:
                    continue
                if os.fsencode(self.root) in data:
                    found.append(data.replace(b"\0", b" "))
            return found

        deadline = time.monotonic() + 5
        while survivors() and time.monotonic() < deadline:
            time.sleep(0.1)
        self.assertEqual(survivors(), [])

    def start(self, name="run"):
        log = self.root / f"{name}.log"
        with log.open("wb") as stream:
            process = subprocess.Popen(
                [shutil.which("bash"), str(ROOT / "night/run.sh"), str(self.conf)], cwd=self.repo,
                env=self.env, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT,
            )
        self.addCleanup(self.kill, process)
        return process, log

    def kill(self, process):
        if process.poll() is None:
            for pid in descendants(process.pid):
                try:
                    os.kill(pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
        process.wait(timeout=10)

    def wait_until(self, condition, process, log):
        deadline = time.monotonic() + 40
        while not condition():
            if process.poll() is not None or time.monotonic() > deadline:
                self.fail("the run did not reach the expected point:\n" + log.read_text())
            time.sleep(0.05)

    def reboot_during_call(self, number):
        """Kill every process of a run after the writes of a call and before its result."""
        (self.wt / "hold").write_text(str(number))
        process, log = self.start()
        self.wait_until((self.wt / "held").exists, process, log)
        self.kill(process)
        (self.wt / "hold").unlink()
        (self.wt / "held").unlink()
        self.assert_no_survivors()

    # Preflight and the service environment

    def test_empty_service_path_finds_the_tools_named_in_the_config(self):
        folder = self.plan("solo", 2)
        main = self.tip("main")
        first = ready(self.read("solo", folder), 1)
        self.script([
            step(run_prompt(folder, 1), {
                "plan/solo": {f"{folder}/README.md": first},
                "feat/solo/F1-feature-1": {"feature-1.txt": "one\n"},
            }),
            step(run_prompt(folder, 2), {"plan/solo": {f"{folder}/README.md": ready(first, 2)}}),
        ])
        result = self.drive(PATH="")
        self.assert_exit(result, 0)
        self.assertIn("all queued plans are ready for review", result.stderr)
        self.assertEqual(self.prompts(), [run_prompt(folder, 1), run_prompt(folder, 2)])
        argv = self.argv()[0]
        self.assertEqual(argv[2:6], ["--model", "sonnet", "--output-format", "json"])
        self.assertNotIn("--max-budget-usd", argv)
        settings = json.loads(argv[argv.index("--settings") + 1])
        self.assertIn("Bash(git status --porcelain)", settings["permissions"]["allow"])
        self.assertEqual(len(set((self.wt / "pids").read_text().split())), 2)
        boxes = [json.loads(line) for line in self.bwrap_calls.read_text(encoding="utf-8").splitlines()]
        inner = [box[box.index("--") + 1:] for box in boxes]
        self.assertIn(["claude", "--version"], inner)
        self.assertIn(["claude", "--help"], inner)
        self.assertIn("--unshare-net", boxes[inner.index(["git", "status", "--porcelain"])])
        self.assert_published("plan/solo", "feat/solo/F1-feature-1", "feat/solo/F2-feature-2")
        self.assert_main(main)
        self.assertEqual(
            [row[0] for row in self.journal() if row[0] != "push"],
            ["init", "begin-wave", "cost", "end-wave", "begin-wave", "cost", "end-wave", "finish"],
        )
        # A restart in the same night only repeats the pushes.
        self.assert_exit(self.drive(), 0)
        self.assertEqual(len(self.prompts()), 2)

    def test_failed_preflight_names_its_cause_and_launches_nothing(self):
        folder = self.plan("solo")
        self.script([])
        tools = self.root / "tools"
        tools.mkdir()
        for name in ("bash", "git", "timeout", "python3", "flock", "date", "realpath", "sha256sum",
                     "find", "sort", "mktemp", "mkdir", "mkfifo", "head", "rm", "mv", "sleep"):
            (tools / name).symlink_to(shutil.which(name, path="/usr/local/bin:/usr/bin:/bin"))
        for name in ("claude", "bwrap", "socat", "python"):
            (tools / name).symlink_to(self.bin / name)
        config, queue = self.conf.read_text(encoding="utf-8"), self.queue.read_text(encoding="utf-8")
        cases = (
            ("node", {"PATH": shlex.quote(str(tools))}, "", "missing required executable: node (PATH="),
            ("relative PATH", {"PATH": "bin:/usr/bin"}, "", "relative directory"),
            ("writable PATH", {"PATH": shlex.quote(f"{self.wt}:{self.path}")}, "", "under a writable tree"),
            ("red check", {"CHECK": "(git no-such-command)"}, "", "offline CHECK failed"),
            ("isolation", {}, "", "isolation unavailable"),
            ("traversal", {}, "plans/../outside\n", "invalid queue entry"),
            ("duplicate", {}, folder + "\r\n", "duplicate queue entry"),
        )
        for name, changes, extra, message in cases:
            with self.subTest(name):
                self.conf.write_text(config, encoding="utf-8")
                self.configure(**changes)
                self.queue.write_text(queue + extra, encoding="utf-8")
                if name == "isolation":
                    self.refuse.touch()
                result = self.drive(PATH="")
                self.refuse.unlink(missing_ok=True)
                self.assert_exit(result, 2)
                self.assertIn(message, result.stderr)
                self.assertEqual(self.calls.read_text(encoding="utf-8"), "")
                self.assertEqual(list(self.state_dir.iterdir()), [])

    def test_report_directory_must_be_separate_from_repo(self):
        self.plan("solo")
        self.script([])
        self.report_dir = self.repo / "reports"
        self.report_dir.mkdir()
        self.configure(REPORT_DIR=shlex.quote(str(self.report_dir)))
        result = self.drive()
        self.assert_exit(result, 2)
        self.assertIn("must be separate locations", result.stderr)
        self.assertEqual(self.prompts(), [])
        self.assertEqual(list(self.report_dir.iterdir()), [])

    def test_failed_isolation_preflight_writes_the_morning_report(self):
        self.plan("solo")
        self.script([])
        self.report_dir = self.root / "reports"
        self.report_dir.mkdir()
        self.configure(REPORT_DIR=shlex.quote(str(self.report_dir)))
        self.refuse.touch()
        result = self.drive(PATH="")
        self.assert_exit(result, 2)
        self.assertIn("isolation unavailable", result.stderr)
        self.assertEqual(self.prompts(), [])
        [report] = self.report_dir.glob("*.md")
        lines = report.read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], f"# Night {report.stem}: stopped for safety")
        stops = lines[lines.index("### Stops"):lines.index("## Ready for review")]
        self.assertTrue(any("preflight failed; no model call was made" in line for line in stops), stops)

    def test_two_queue_entries_with_one_slug_are_refused(self):
        folder = self.plan("solo")
        copy = "plans/2026-01-02-solo-again"
        shutil.copytree(self.repo / folder, self.repo / copy)
        self.git("add", copy)
        self.git("commit", "-m", "Copy a plan")
        self.git("push", "origin", "main")
        with self.queue.open("a", encoding="utf-8") as queue:
            print(copy, file=queue)
        self.script([])
        result = self.drive()
        self.assert_exit(result, 2)
        self.assertIn("share the plan slug solo", result.stderr)
        self.assertEqual(self.calls.read_text(encoding="utf-8"), "")

    def test_a_closed_window_launches_nothing(self):
        self.plan("solo")
        self.script([])
        self.window(2, 3)
        result = self.drive()
        self.assert_exit(result, 0)
        self.assertIn("outside the night window", result.stderr)
        self.assertEqual(self.calls.read_text(encoding="utf-8"), "")
        self.assertEqual(list(self.state_dir.iterdir()), [])

    def test_closed_window_writes_no_morning_report(self):
        self.plan("solo")
        self.script([])
        self.report_dir = self.root / "reports"
        self.report_dir.mkdir()
        self.configure(REPORT_DIR=shlex.quote(str(self.report_dir)))
        self.window(2, 3)
        result = self.drive()
        self.assert_exit(result, 0)
        self.assertIn("outside the night window", result.stderr)
        self.assertEqual(self.prompts(), [])
        self.assertEqual(list(self.report_dir.iterdir()), [])

    # Lock, restart and recovery

    def test_only_one_of_two_racing_runs_holds_the_clone(self):
        folder = self.plan("solo")
        done = ready(self.read("solo", folder), 1)
        self.script([step(run_prompt(folder, 1), {"plan/solo": {f"{folder}/README.md": done}}, sleep=5)])
        runs = [self.start("one"), self.start("two")]
        for process, _ in runs:
            process.wait(timeout=60)
        logs = "\n".join(log.read_text() for _, log in runs)
        self.assertEqual(sorted(process.returncode for process, _ in runs), [0, 2], logs)
        [loser] = [log for process, log in runs if process.returncode == 2]
        self.assertIn("holds the lock", loser.read_text())
        self.assertEqual(len(self.prompts()), 1)

    def test_reboot_after_a_committed_wave_does_not_replay_it(self):
        folder = self.plan("solo", 2)
        first = ready(self.read("solo", folder), 1)
        self.script([
            step(run_prompt(folder, 1), {"plan/solo": {f"{folder}/README.md": first}}),
            step(run_prompt(folder, 2), {"plan/solo": {f"{folder}/README.md": ready(first, 2)}}),
        ])
        self.reboot_during_call(1)
        self.assertEqual([row[0] for row in self.journal()], ["init", "begin-wave"])
        self.assert_exit(self.drive(), 0)
        self.assertEqual(self.prompts(), [run_prompt(folder, 1), run_prompt(folder, 2)])
        for event in ("begin-wave", "end-wave"):
            self.assertEqual([row[2] for row in self.rows(event)], ["1", "2"])
        self.assert_published("plan/solo")

    def test_reboot_without_a_commit_allows_no_second_attempt(self):
        folder = self.plan("solo")
        self.script([step(run_prompt(folder, 1))])
        self.reboot_during_call(1)
        for _ in range(2):
            result = self.drive()
            self.assert_exit(result, 1)
            self.assertIn("no-progress", result.stderr)
        self.assertEqual(self.prompts(), [run_prompt(folder, 1)])
        self.assertEqual(len(self.rows("begin-wave")), 1)
        self.assertEqual(len(self.rows("end-wave")), 1)

    def test_reboot_during_a_running_wave_keeps_its_lock_and_publishes_nothing(self):
        folder = self.plan("solo")
        seeded = self.tip("plan/solo")
        running = edit(self.read("solo", folder), "| 1 | `", "⬜", "🔄 since 2026-01-01 22:00")
        self.script([step(run_prompt(folder, 1), {"plan/solo": {f"{folder}/README.md": running}})])
        self.reboot_during_call(1)
        for _ in range(2):
            result = self.drive()
            self.assert_exit(result, 1)
            self.assertIn("wave-running", result.stderr)
        self.assertEqual(len(self.prompts()), 1)
        self.assertEqual(self.tip("plan/solo", self.origin), seeded)
        self.assertEqual(self.read("solo", folder), running)

    def test_reboot_after_a_committed_replan_keeps_its_single_attempt(self):
        folder = self.plan("solo", 2)
        readme, log = f"{folder}/README.md", f"{folder}/problems.md"
        broken = failed(self.read("solo", folder), "I1")
        again = replanned(broken, "I1", ["C"])
        second = ready(again, 2)
        items = "wave 1 / task A / feature F1"
        self.script([
            step(run_prompt(folder, 1), {"plan/solo": {readme: broken, log: problem_log(("I1", items, "open"))}}),
            step(replan_prompt(folder, "F1"), {"plan/solo": {
                readme: again, f"{folder}/waves/w03.md": fix_wave(["C"]),
                log: problem_log(("I1", items, "→ task C (wave 3)")),
            }}),
            step(run_prompt(folder, 2), {"plan/solo": {readme: second}}),
            step(run_prompt(folder, 3), {"plan/solo": {readme: fixed(second, "I1"), log: problem_log()}}),
        ])
        self.reboot_during_call(2)
        self.assert_exit(self.drive(), 0)
        self.assertEqual(self.prompts(), [
            run_prompt(folder, 1), replan_prompt(folder, "F1"), run_prompt(folder, 2), run_prompt(folder, 3),
        ])
        self.assertEqual(self.argv()[1][3], "opus")
        self.assertEqual(len(self.rows("begin-replan")), 1)
        [end] = self.rows("end-replan")
        self.assertTrue(end[4].startswith("verified "), end[4])
        self.assertEqual(self.rows("park"), [])

    def test_reboot_during_an_unchanged_replan_parks_without_a_second_one(self):
        folder = self.plan("solo")
        readme, log = f"{folder}/README.md", f"{folder}/problems.md"
        broken = failed(self.read("solo", folder), "I1")
        self.script([
            step(run_prompt(folder, 1), {"plan/solo": {
                readme: broken, log: problem_log(("I1", "wave 1 / task A / feature F1", "open")),
            }}),
            step(replan_prompt(folder, "F1")),
        ])
        self.reboot_during_call(2)
        self.assert_exit(self.drive(), 1)
        self.assertEqual(self.prompts(), [run_prompt(folder, 1), replan_prompt(folder, "F1")])
        self.assertEqual([row[2] for row in self.rows("park")], ["F1"])
        self.assertEqual(self.rows("finish", folder)[0][4], "parked")
        self.assert_published("plan/solo")

    def test_a_signal_reaps_the_session_keeps_evidence_and_publishes_finished_plans(self):
        first, second = self.plan("first"), self.plan("second")
        seeded = self.tip("plan/second")
        self.configure(CALL_SECONDS="120")
        done = ready(self.read("first", first), 1)
        self.script([
            step(run_prompt(first, 1), {"plan/first": {f"{first}/README.md": done}}),
            step(run_prompt(second, 1), sleep=60),
        ])
        process, log = self.start()
        self.wait_until(lambda: len(self.argv()) == 2, process, log)
        process.send_signal(signal.SIGTERM)
        self.assertEqual(process.wait(timeout=30), 1, log.read_text())
        self.assert_no_survivors()
        self.assert_published("plan/first", "feat/first/F1-feature-1")
        self.assertEqual(self.tip("plan/second", self.origin), seeded)
        self.assertEqual([row[0] for row in self.rows("begin-wave", second)], ["begin-wave"])
        self.assertEqual(self.rows("end-wave", second) + self.rows("halt") + self.rows("skip"), [])
        self.assert_exit(self.drive(), 1)
        self.assertEqual(len(self.prompts()), 2)

    def test_truncated_state_blocks_the_night(self):
        folder = self.plan("solo")
        done = ready(self.read("solo", folder), 1)
        self.script([step(run_prompt(folder, 1), {"plan/solo": {f"{folder}/README.md": done}})])
        self.assert_exit(self.drive(), 0)
        [state] = self.state_dir.glob("*.tsv")
        truncated = state.read_bytes()[:-1]
        state.write_bytes(truncated)
        result = self.drive()
        self.assert_exit(result, 2)
        self.assertIn("truncated journal", result.stderr)
        self.assertEqual(state.read_bytes(), truncated)
        self.assertEqual(len(self.prompts()), 1)

    # Spending

    def test_each_call_is_capped_by_the_remaining_budget(self):
        folder = self.plan("solo", 3)
        self.configure(BUDGET_USD="1.00")
        text = self.read("solo", folder)
        steps = []
        for wave, cost in ((1, 0.25), (2, 0.5), (3, 0.25)):
            text = ready(text, wave)
            steps.append(step(run_prompt(folder, wave), {"plan/solo": {f"{folder}/README.md": text}}, cost=cost))
        self.script(steps)
        self.assert_exit(self.drive(), 0)
        self.assertEqual([argv[argv.index("--max-budget-usd") + 1] for argv in self.argv()],
                         ["1.000000", "0.750000", "0.250000"])

    def test_an_unknown_cost_under_a_cap_forbids_another_call(self):
        folder = self.plan("solo", 2)
        self.configure(BUDGET_USD="1.00")
        first = ready(self.read("solo", folder), 1)
        self.script([step(run_prompt(folder, 1), {"plan/solo": {f"{folder}/README.md": first}}, cost=None)])
        for _ in range(2):
            result = self.drive()
            self.assert_exit(result, 1)
            self.assertIn("reported no cost", result.stderr)
        self.assertEqual(len(self.prompts()), 1)
        [skip] = self.rows("skip", folder)
        self.assertEqual(skip[2], "2")
        self.assert_published("plan/solo")

    # Publication and unverified results

    def test_a_rejected_push_is_reported_and_retried_without_replaying(self):
        folder = self.plan("solo")
        done = ready(self.read("solo", folder), 1)
        self.script([step(run_prompt(folder, 1), {"plan/solo": {f"{folder}/README.md": done}})])
        lock = self.origin / "refs/heads/feat/solo/F1-feature-1.lock"
        lock.parent.mkdir(parents=True)
        lock.touch()
        result = self.drive()
        self.assert_exit(result, 1)
        self.assertIn("not published", result.stderr)
        self.assertNotIn("all queued plans are ready", result.stderr)
        outcomes = {row[2]: row[4] for row in self.rows("push", folder)}
        self.assertEqual(outcomes, {
            "refs/heads/plan/solo": "ok", "refs/heads/feat/solo/F1-feature-1": "failed: push rejected",
        })
        self.assert_published("plan/solo")
        lock.unlink()
        self.assert_exit(self.drive(), 0)
        self.assertEqual(len(self.prompts()), 1)
        self.assert_published("plan/solo", "feat/solo/F1-feature-1")

    def test_a_replan_without_a_new_task_is_never_published(self):
        folder = self.plan("solo")
        seeded = self.tip("plan/solo")
        readme, log = f"{folder}/README.md", f"{folder}/problems.md"
        broken = failed(self.read("solo", folder), "I1")
        items = "wave 1 / task A / feature F1"
        self.script([
            step(run_prompt(folder, 1), {"plan/solo": {readme: broken, log: problem_log(("I1", items, "open"))}}),
            step(replan_prompt(folder, "F1"), {"plan/solo": {log: problem_log(("I1", items, "→ task A (wave 1)"))}}),
        ])
        for _ in range(2):
            self.assert_exit(self.drive(), 1)
        self.assertEqual(len(self.prompts()), 2)
        [end] = self.rows("end-replan")
        self.assertTrue(end[4].startswith("stop invalid-replan:"), end[4])
        self.assertEqual(self.tip("plan/solo", self.origin), seeded)

    def test_a_session_that_touches_another_plan_publishes_neither(self):
        first, second = self.plan("first"), self.plan("second")
        seeded = {name: self.tip(f"plan/{name}") for name in ("first", "second")}
        done = ready(self.read("first", first), 1)
        self.script([step(run_prompt(first, 1), {
            "plan/first": {f"{first}/README.md": done},
            "plan/second": {f"{second}/history.md": "Not yours"},
        })])
        for _ in range(2):
            result = self.drive()
            self.assert_exit(result, 1)
        self.assertEqual(self.prompts(), [run_prompt(first, 1)], result.stderr)
        for name, folder in (("first", first), ("second", second)):
            self.assertIn("unexpected-refs", self.rows("stop", folder)[-1][4])
            self.assertEqual(self.tip(f"plan/{name}", self.origin), seeded[name])

    # Re-plans and parking

    def test_a_replan_over_the_task_limit_is_reverted_and_its_feature_parked(self):
        folder = self.plan("solo", 2)
        main = self.tip("main")
        readme, log = f"{folder}/README.md", f"{folder}/problems.md"
        broken = failed(self.read("solo", folder), "I1")
        items = "wave 1 / task A / feature F1"
        parked = edit(ready(broken, 2), "| F1 |", "| ⚠️ I1 | I1 |", "| ⏸ parked | morning — I1 |")
        self.script([
            step(run_prompt(folder, 1), {"plan/solo": {readme: broken, log: problem_log(("I1", items, "open"))}}),
            step(replan_prompt(folder, "F1"), {"plan/solo": {
                readme: replanned(broken, "I1", ["C", "D", "E", "F"]),
                f"{folder}/waves/w03.md": fix_wave(["C", "D", "E", "F"]),
                log: problem_log(("I1", items, "→ task C (wave 3)")),
            }}),
            step(run_prompt(folder, 2, "F1"), {"plan/solo": {readme: parked}}),
        ])
        result = self.drive()
        self.assert_exit(result, 1)
        self.assertEqual(len(self.prompts()), 3, result.stderr)
        [park] = self.rows("park")
        self.assertEqual(park[2], "F1")
        self.assertIn("replan-task-count", park[4])
        [end] = self.rows("end-replan")
        self.assertTrue(end[4].startswith("reverted "), end[4])
        # Oldest first: the failed wave, the rejected child, its revert and wave 2.
        self.assertTrue(self.git("log", "-1", "--format=%s", "plan/solo~1").startswith("Revert "))
        self.assertEqual(self.tip("plan/solo~1^{tree}"), self.tip("plan/solo~3^{tree}"))
        self.assertFalse((self.wt / "solo-plan" / folder / "waves/w03.md").exists())
        self.assert_published("plan/solo", "feat/solo/F1-feature-1", "feat/solo/F2-feature-2")
        self.assert_main(main)

    def test_a_renamed_lockfile_parks_only_its_feature_even_at_review(self):
        (self.repo / "Cargo.lock").write_text("seed\n", encoding="utf-8")
        self.git("add", "Cargo.lock")
        self.git("commit", "-m", "Add a lockfile")
        self.git("push", "origin", "main")
        folder = self.plan("solo", 2)
        main = self.tip("main")
        first = ready(self.read("solo", folder), 1)
        self.script([
            step(run_prompt(folder, 1), {
                "plan/solo": {f"{folder}/README.md": first},
                "feat/solo/F1-feature-1": {"Cargo.lock": None, "notes.txt": "seed\n"},
            }),
            step(run_prompt(folder, 2, "F1"), {
                "plan/solo": {f"{folder}/README.md": ready(first, 2)},
                "feat/solo/F2-feature-2": {"feature-2.txt": "two\n"},
            }),
        ])
        result = self.drive()
        self.assert_exit(result, 1)
        [park] = self.rows("park")
        self.assertEqual(park[2], "F1")
        self.assertIn("Cargo.lock", park[4])
        self.assertEqual(self.rows("finish", folder)[0][4], "parked")
        self.assertNotIn("all queued plans are ready", result.stderr)
        self.assert_published("plan/solo", "feat/solo/F1-feature-1", "feat/solo/F2-feature-2")
        self.assert_main(main)

    def test_failures_are_replanned_in_feature_order_and_parked_waves_skipped(self):
        folder = self.plan("solo", 2)
        readme, log = f"{folder}/README.md", f"{folder}/problems.md"
        broken = failed(self.read("solo", folder), "I2")
        other = ("I1", "wave 1 / feature F2", "open")
        items = "wave 1 / task A / feature F1"
        again = replanned(broken, "I2", ["C"])
        parked = edit(again, "| F2 |", "| ⬜ | wave 2 |", "| ⏸ parked | morning — I1 |")
        parked = edit(parked, "| B |", "⬜", "⏸")
        self.script([
            step(run_prompt(folder, 1), {"plan/solo": {readme: broken, log: problem_log(other, ("I2", items, "open"))}}),
            step(replan_prompt(folder, "F1"), {"plan/solo": {
                readme: again, f"{folder}/waves/w03.md": fix_wave(["C"]),
                log: problem_log(other, ("I2", items, "→ task C (wave 3)")),
            }}),
            step(replan_prompt(folder, "F2"), result="The re-plan limit stops this."),
            step(run_prompt(folder, 3, "F2"), {"plan/solo": {readme: fixed(parked, "I2"), log: problem_log(other)}}),
        ])
        result = self.drive()
        self.assert_exit(result, 1)
        self.assertEqual(self.prompts(), [
            run_prompt(folder, 1), replan_prompt(folder, "F1"),
            replan_prompt(folder, "F2"), run_prompt(folder, 3, "F2"),
        ], result.stderr)
        self.assertEqual([row[2] for row in self.rows("park")], ["F2"])
        self.assertEqual(self.rows("finish", folder)[0][4], "parked")

    # Stops

    def test_each_failed_wave_stops_only_its_own_plan(self):
        names = ("capability", "gate", "unchanged", "nonzero", "denied", "good")
        folders = {name: self.plan(name) for name in names}
        main = self.tip("main")
        checkout = self.wt / "gate-plan"
        wave = checkout / folders["gate"] / "waves/w01.md"
        wave.write_text(wave.read_text(encoding="utf-8").replace("Depends on: nothing.", "Depends on: F1 merged."),
                        encoding="utf-8")
        self.git("commit", "-am", "Wait for a merge", cwd=checkout)
        stopped = (self.read("capability", folders["capability"], "waves/w01.md")
                   + "\nFinished 2026-01-01 22:01.\nStop capability-missing: task A needs task mode — next: day\n")
        done = ready(self.read("good", folders["good"]), 1)
        self.script([
            step(run_prompt(folders["capability"], 1),
                 {"plan/capability": {f"{folders['capability']}/waves/w01.md": stopped}},
                 result="Everything is finished and ready!"),
            step(run_prompt(folders["unchanged"], 1)),
            step(run_prompt(folders["nonzero"], 1), exit=1),
            step(run_prompt(folders["denied"], 1), denials=1),
            step(run_prompt(folders["good"], 1), {"plan/good": {f"{folders['good']}/README.md": done}}),
        ])
        result = self.drive()
        self.assert_exit(result, 1)
        self.assertEqual(len(self.prompts()), 5, result.stderr)
        causes = {name: self.rows("stop", folders[name])[-1][4].split(":")[0] for name in names[:-1]}
        self.assertEqual(causes, {
            "capability": "capability-missing", "gate": "feature-unmerged", "unchanged": "no-progress",
            "nonzero": "error", "denied": "error",
        })
        self.assertEqual(self.rows("finish", folders["good"])[0][4], "review")
        self.assert_published(*(f"plan/{name}" for name in names))
        self.assert_main(main)
        self.assert_exit(self.drive(), 1)
        self.assertEqual(len(self.prompts()), 5)

    def test_a_stop_of_the_last_wave_is_kept_when_nothing_is_next(self):
        folder = self.plan("solo")
        broken = failed(self.read("solo", folder), "I1")
        stopped = (self.read("solo", folder, "waves/w01.md")
                   + "\nFinished 2026-01-01 22:01.\nStop design-conflict: a merge needs a person — next: day\n")
        self.script([step(run_prompt(folder, 1), {"plan/solo": {
            f"{folder}/README.md": broken,
            f"{folder}/waves/w01.md": stopped,
            f"{folder}/problems.md": problem_log(("I1", "wave 1 / task A / feature F1", "open")),
        }})])
        for _ in range(2):
            self.assert_exit(self.drive(), 1)
        self.assertEqual(self.prompts(), [run_prompt(folder, 1)])
        self.assertTrue(self.rows("stop", folder)[-1][4].startswith("design-conflict:"))
        self.assert_published("plan/solo")

    def test_a_call_over_its_time_limit_is_cut_and_the_queue_continues(self):
        slow, after = self.plan("slow"), self.plan("after")
        self.configure(CALL_SECONDS="1")
        self.script([step(run_prompt(slow, 1), sleep=30), step(run_prompt(after, 1))])
        started = time.monotonic()
        result = self.drive()
        self.assertLess(time.monotonic() - started, 25)
        self.assert_exit(result, 1)
        self.assertEqual(self.prompts(), [run_prompt(slow, 1), run_prompt(after, 1)], result.stderr)
        self.assertTrue(self.rows("stop", slow)[-1][4].startswith("timeout:"), result.stderr)
        self.assert_no_survivors()

    def test_a_usage_limit_forbids_further_calls(self):
        first, second = self.plan("first"), self.plan("second")
        self.script([step(run_prompt(first, 1), subtype="error_max_budget_usd", exit=1)])
        for _ in range(2):
            self.assert_exit(self.drive(), 1)
        self.assertEqual(self.prompts(), [run_prompt(first, 1)])
        [skip] = self.rows("skip", second)
        self.assertTrue(skip[4].startswith("limit:"), skip[4])
        self.assert_published("plan/first", "plan/second")

    def test_a_changed_main_forbids_further_calls_and_publication(self):
        first = self.plan("first")
        self.plan("second")
        main, seeded = self.tip("main"), self.tip("plan/first")
        done = ready(self.read("first", first), 1)
        self.script([step(run_prompt(first, 1), {
            "main": {"intrusion.txt": "not allowed\n"},
            "plan/first": {f"{first}/README.md": done},
        })])
        for _ in range(2):
            self.assert_exit(self.drive(), 2)
        self.assertEqual(self.prompts(), [run_prompt(first, 1)])
        self.assertEqual(self.tip("main", self.origin), main)
        self.assertEqual(self.tip("plan/first", self.origin), seeded)


if __name__ == "__main__":
    unittest.main()
