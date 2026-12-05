"""Exercise the morning report against a real local repository and journal."""
from pathlib import Path
import os
import stat
import subprocess
import sys
import tempfile
import time
import unittest

NIGHT = "2026-12-05"
FIRST = "plans/2026-12-05-first"
SECOND = "plans/2026-12-05-second"
ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "night/report.py"

sys.path.insert(0, str(ROOT / "night"))
from report import read_journal, read_plan, render


def epoch(hour, minute):
    day = 6 if hour < 12 else 5
    return int(time.mktime((2026, 12, day, hour, minute, 0, -1, -1, -1)))


def clock(hour, minute):
    return time.strftime("%H:%M", time.localtime(epoch(hour, minute)))


def section(report, heading):
    return report.split(f"{heading}\n\n", 1)[1].split("\n\n#", 1)[0].strip()


class Scenario:
    def __init__(self, directory):
        self.repo = Path(directory)
        self.journal = self.repo / f"{NIGHT}.tsv"
        self.env = os.environ | {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Night Test")
        self.git("config", "user.email", "night@example.test")
        self.git("commit", "--allow-empty", "-m", "Start")
        self.base = self.git("rev-parse", "HEAD")
        self.plans = [(FIRST, "first")]
        self.rows = []
        self.record((22, 0), "init", "-", NIGHT, "night config")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], check=True,
                              capture_output=True, env=self.env).stdout.decode("utf-8").strip()

    def seed_plan(self, folder, slug, parked=False, brief=True, waiting=False):
        self.git("checkout", "-b", f"plan/{slug}", "main")
        plan = self.repo / folder
        (plan / "reviews").mkdir(parents=True)
        track = "⏸ parked | I2" if parked else "✅ done | -"
        branch = f"feat/{slug}/F2-feature-2"
        (plan / "README.md").write_text(
            f"# {slug}\n\n"
            "## Features\n\n"
            "| ID | Slug | Title | P | Tasks (wave) | Done when | Status | Waiting for | Branch | Merged |\n"
            "|---|---|---|---|---|---|---|---|---|---|\n"
            f"| F1 | `feature-1` | First feature | P1 | A (1) | First check | {track} | - | - |\n"
            f"| F2 | `feature-2` | Second feature | P2 | B (2) | Second check passes | 👀 review | review | `{branch}` | - |\n"
            "\n## Waves\n\n"
            "| Wave | File | Tasks | Status |\n"
            "|---|---|---|---|\n"
            "| 1 | `waves/w01.md` | A | ✅ |\n"
            "| 2 | `waves/w02.md` | B | ✅ |\n"
            "| 3 | `waves/w03.md` | C | ✅ |\n"
            + ("| 4 | `waves/w04.md` | D | ⬜ |\n" if waiting else "")
            + "\n## Tasks\n\n"
            "| ID | Slug | Feature | Wave | Complexity | Status |\n"
            "|---|---|---|---|---|---|\n"
            "| A | `first` | F1 | 1 | low | ✅ |\n"
            "| B | `second` | F2 | 2 | low | ✅ |\n"
            "| C | `fix` | F1 | 3 | low | ✅ |\n"
            + ("| D | `next` | F2 | 4 | low | ⬜ |\n" if waiting else ""),
            encoding="utf-8",
        )
        log = "# Open problems\nNext ID: I3\n\n"
        if parked:
            log += ("- **[I1 · wave 1 · task A · feature F1] initial check fails** "
                    "— where: `a.txt:1`; expected / got; proposal: fix; status: closed\n"
                    "- **[I2 · wave 3 · task C · feature F1] check fails** "
                    "— where: `a.txt:1`; expected / got; proposal: fix; status: open\n")
        (plan / "problems.md").write_text(log, encoding="utf-8")
        if brief:
            (plan / "reviews/F2-feature-2.md").write_text(
                "# F2 · Second feature\n\n👀 review since 2026-12-05 22:30\n\n"
                "## Essence\n\nThe second check\nnow passes.\n\n"
                "## How to test\n\n1. Open the review.\n2. Run the second check.\n\n"
                "## Worth a look\n\nCheck the first input.\n", encoding="utf-8",
            )
        self.git("add", "--", folder)
        self.git("commit", "-m", f"Seed {slug} plan")
        self.git("branch", branch)
        if parked:
            self.git("branch", f"feat/{slug}/F1-feature-1")

    def record(self, when, event, folder, subject, detail, base=None):
        if base is None:
            base = self.base
        for raw, escaped in (("%", "%25"), ("\t", "%09"), ("\r", "%0D"), ("\n", "%0A")):
            detail = detail.replace(raw, escaped)
        self.rows.append("\t".join(("v1", str(epoch(*when)), event, folder, subject, base, detail)))

    def call(self, begin, end, folder, kind, subject, detail="-", cost="250000"):
        self.record(begin, f"begin-{kind}", folder, subject, detail)
        self.record(end, "cost", folder, subject, cost)
        self.record(end, f"end-{kind}", folder, subject, "verified (result=ok kind=test)")

    def push_all(self, when, folder, slug):
        refs = self.git("for-each-ref", "--format=%(refname)", f"refs/heads/plan/{slug}",
                        f"refs/heads/feat/{slug}/")
        for ref in refs.splitlines():
            self.record(when, "push", folder, ref, "ok", self.git("rev-parse", ref))

    def parked_night(self):
        self.seed_plan(FIRST, "first", parked=True)
        self.seed_plan(SECOND, "second")
        self.plans.append((SECOND, "second"))
        self.call((22, 1), (22, 14), FIRST, "wave", "1")
        self.call((22, 15), (22, 21), FIRST, "replan", "F1", "remaining=750000 entries=I1", cost="-")
        self.call((22, 22), (22, 30), FIRST, "wave", "2")
        self.call((22, 31), (22, 40), FIRST, "wave", "3", cost="250001")
        self.record((22, 41), "park", FIRST, "F1", "entries=I2: still failing after tonight's re-plan")
        self.push_all((22, 42), FIRST, "first")
        self.record((22, 43), "finish", FIRST, "-", "parked")
        self.call((22, 44), (22, 50), SECOND, "wave", "1")
        self.push_all((22, 51), SECOND, "second")
        self.record((22, 52), "finish", SECOND, "-", "review")
        self.save()

    def clean_night(self, brief=True):
        self.seed_plan(FIRST, "first", brief=brief)
        self.call((22, 1), (22, 14), FIRST, "wave", "1")
        self.push_all((22, 15), FIRST, "first")
        self.record((22, 16), "finish", FIRST, "-", "review")
        self.save()

    def save(self, newline=True):
        self.journal.write_bytes(("\n".join(self.rows) + ("\n" if newline else "")).encode("utf-8"))

    def render(self, exit_code=0):
        rows, error = read_journal(self.journal)
        plans = [read_plan(self.repo, folder, slug) for folder, slug in self.plans]
        return render(NIGHT, "22:00-06:00", exit_code, None, plans, rows, error, [])

    def cli(self, exit_code, *args):
        queue = [arg for folder, slug in self.plans for arg in ("--plan", folder, slug)]
        return subprocess.run(
            [sys.executable, "-B", "-I", REPORT, "--journal", self.journal, "--night", NIGHT,
             "--window", "22:00-06:00", "--repo", self.repo, "--exit", str(exit_code), *queue, *args],
            capture_output=True, env=self.env,
        )


class ReportTests(unittest.TestCase):
    def setUp(self):
        directory = self.enter_tempdir()
        self.night = Scenario(directory)

    def enter_tempdir(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        return temporary.name

    def test_parked_night(self):
        self.night.parked_night()
        run = self.night.cli(1, "--budget", "2.50")
        self.assertEqual(run.returncode, 0, run.stderr.decode("utf-8"))
        output = run.stdout.decode("utf-8")
        self.assertTrue(output.startswith(f"# Night {NIGHT}: needs attention\n"))
        self.assertEqual([line for line in output.splitlines() if line.startswith("## ")],
                         ["## Needs you", "## Ready for review", "## Did not start", "## Waves that ran"])
        parks = section(output, "### Parked features")
        self.assertTrue(parks.startswith("- **F1 · First feature**"))
        self.assertIn("I2 — check fails", parks)
        self.assertIn(f"Night re-plan {clock(22, 15)}–{clock(22, 21)} for I1", parks)
        self.assertIn("still open after it: I2", parks)
        ready = output.split("## Ready for review", 1)[1].split("## Did not start", 1)[0]
        self.assertIn("### F2 · Second feature", ready)
        self.assertIn(f"`/wave-run {FIRST} merge F2` · `$wave-run {FIRST} merge F2`", ready)
        self.assertIn("  1. Open the review.\n  2. Run the second check.", ready)
        self.assertIn("ready since 2026-12-05 22:30", ready)
        self.assertIn("spent $1.01 of $2.50, 1 call without a cost", output)
        self.assertEqual(len(section(output, "## Waves that ran").splitlines()[2:]), 5)

    def test_clean_night(self):
        self.night.clean_night()
        output = self.night.render()
        self.assertTrue(output.startswith(f"# Night {NIGHT}: all queued plans are ready for review\n"))
        self.assertEqual(section(output, "### Parked features"), "Nothing.")
        self.assertEqual(section(output, "### Stops"), "Nothing.")

    def test_never_done_while_stopped(self):
        self.night.clean_night()
        self.assertIn("needs attention", self.night.render(1).splitlines()[0])
        self.assertIn("stopped for safety", self.night.render(2).splitlines()[0])
        self.night.record((22, 17), "stop", FIRST, "2", "stop wave-running: active")
        self.night.save()
        output = self.night.render()
        self.assertIn("needs attention", output.splitlines()[0])
        self.assertIn(f"stopped at {clock(22, 17)} in wave 2: wave-running: active", output)

    def test_halt_and_skip(self):
        self.night.seed_plan(FIRST, "first", waiting=True)
        self.night.record((5, 59), "halt", "-", "-", "deadline: the night window ended at 06:00", "-")
        self.night.record((5, 59), "skip", FIRST, "4", "window ended")
        self.night.save()
        output = self.night.render()
        self.assertIn(f"no more calls from {clock(5, 59)}: deadline: the night window ended at 06:00",
                      section(output, "### Stops"))
        self.assertIn(f"skipped at {clock(5, 59)}: window ended; not started: wave 4",
                      section(output, "## Did not start"))

    def test_moved_ref_is_not_pushed(self):
        self.night.clean_night()
        branch = "feat/first/F2-feature-2"
        self.night.git("checkout", branch)
        self.night.git("commit", "--allow-empty", "-m", "Local change")
        output = self.night.render()
        self.assertIn(f"not pushed tonight: refs/heads/{branch}", section(output, "### Stops"))
        self.assertIn(f"Branch: `{branch}` · not pushed tonight", output)

    def test_missing_and_truncated_journal(self):
        self.night.seed_plan(FIRST, "first")
        self.assertIn(" · no calls · ", self.night.render())
        self.night.save(newline=False)
        output = self.night.render()
        self.assertIn("the night journal is unreadable", section(output, "### Stops"))
        self.assertIn("### F2 · Second feature", output)

    def test_missing_brief(self):
        self.night.clean_night(brief=False)
        self.assertIn("How to test: not recorded — Second check passes", self.night.render())

    def test_write_out(self):
        self.night.clean_night()
        path = self.night.repo / "morning.md"
        run = self.night.cli(0, "--out", path)
        self.assertEqual(run.returncode, 0, run.stderr.decode("utf-8"))
        self.assertEqual(path.read_bytes(), run.stdout)
        self.assertNotIn(b"\r", run.stdout)
        if os.name != "nt":
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o644)
        self.assertEqual(list(path.parent.glob(".night-report-*")), [])
        missing = path.parent / "missing" / path.name
        failed = self.night.cli(0, "--out", missing)
        self.assertEqual(failed.returncode, 1)
        self.assertEqual(failed.stdout, run.stdout)
        self.assertIn(f"report: cannot write {missing}:".encode("utf-8"), failed.stderr)
        with self.subTest("replace failure also removes temporary file"):
            directory = path.parent / "occupied"
            directory.mkdir()
            failed = self.night.cli(0, "--out", directory)
            self.assertEqual(failed.returncode, 1)
            self.assertEqual(failed.stdout, run.stdout)
            self.assertEqual(list(path.parent.glob(".night-report-*")), [])

    def test_notes_and_unread_plan(self):
        self.night.clean_night()
        self.night.plans.append((SECOND, "-"))
        run = self.night.cli(2, "--note", "sandbox refused the call")
        self.assertEqual(run.returncode, 0, run.stderr.decode("utf-8"))
        output = run.stdout.decode("utf-8")
        stops = section(output, "### Stops")
        self.assertTrue(stops.startswith("- **Night** — sandbox refused the call\n"))
        self.assertIn(f"**{SECOND}** — not read in this run", stops)
        self.assertIn(f"`{SECOND}` — not read: not read in this run", section(output, "## Did not start"))


def sample():
    with tempfile.TemporaryDirectory() as directory:
        night = Scenario(directory)
        night.parked_night()
        sys.stdout.buffer.write(night.render(1).encode("utf-8"))
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["sample"]:
        sys.exit(sample())
    unittest.main()
