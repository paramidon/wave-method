"""Run with python <wave skills folder>/wave-plan/scripts/test_status_check.py."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("status_check.py")
README = """# Test plan

## Features

| ID | Status | Waiting for | Merged |
|---|---|---|---|
| F1 | ✅ merged | | abc123 |

## Waves

| Wave | Status |
|---|---|
| 1 | ✅ |

## Tasks

| ID | Status |
|---|---|
| A | ✅ |
"""
PROBLEMS = "# Open problems\nNext ID: I3\n"


class StatusCheckTest(unittest.TestCase):
    def run_check(self, readme=README, problems=PROBLEMS):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            if readme is not None:
                (folder / "README.md").write_text(readme, encoding="utf-8")
            if problems is not None:
                (folder / "problems.md").write_text(problems, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), directory], capture_output=True,
                encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1"))
        if result.returncode != 2:
            self.assertEqual("", result.stderr)
        return result

    def assert_rule(self, rule, readme=README, problems=PROBLEMS):
        result = self.run_check(readme, problems)
        self.assertEqual(1, result.returncode, result.stdout)
        lines = result.stdout.splitlines()
        self.assertEqual(1, len(lines), result.stdout)
        self.assertRegex(lines[0], r"(README|problems)\.md:\d+: " + rule + r": .+")

    def test_clean(self):
        result = self.run_check()
        self.assertEqual((0, ""), (result.returncode, result.stdout))

    def test_red_without_entry(self):
        self.assert_rule("red-without-entry", README.replace("| A | ✅ |", "| A | ⚠️ |"))

    def test_entry_names_closed(self):
        problems = PROBLEMS + (
            "- **[I1 · task A]** status: open\n"
            "- **[I2 · task A]** status: closed\n")
        self.assert_rule("entry-names-closed",
                         README.replace("| A | ✅ |", "| A | ⚠️ I1, I2 |"), problems)

    def test_entry_all_done(self):
        self.assert_rule("entry-all-done", problems=PROBLEMS + (
            "- **[I1 · wave 1, task A, feature F1]** status: open\n"))

    def test_merged_fields(self):
        self.assert_rule("merged-fields", README.replace("| | abc123 |", "| pending | |"))

    def test_merged_hash_on_unmerged(self):
        self.assert_rule("merged-fields", README.replace(
            "| F1 | ✅ merged | | abc123 |", "| F1 | 👀 review | review | abc123 |"))

    def test_waiting_missing(self):
        self.assert_rule("waiting-missing", README.replace(
            "| F1 | ✅ merged | | abc123 |", "| F1 | ⬜ | | |"))

    def test_review_feature(self):
        readme = README.replace("| F1 | ✅ merged | | abc123 |", "| F1 | 👀 review | review | |")
        result = self.run_check(readme)
        self.assertEqual((0, ""), (result.returncode, result.stdout))
        self.assert_rule("waiting-missing", readme.replace("| review | |", "| | |"))

    def test_next_id(self):
        self.assert_rule("next-id", problems=PROBLEMS + (
            "- **[I3 · task A]** status: closed\n"))

    def test_row_cells(self):
        self.assert_rule("row-cells", README.replace("| A | ✅ |", "| A | ✅ | extra |"))

    def test_missing_readme(self):
        result = self.run_check(None)
        self.assertEqual(2, result.returncode)

    def test_extra_columns_without_waiting_for(self):
        readme = README.replace(" | Waiting for", "").replace(
            "|---|---|---|---|", "|---|---|---|").replace(
            "| F1 | ✅ merged | | abc123 |", "| F1 | ✅ merged | abc123 |")
        readme = readme.replace("| Wave | Status |", "| Wave | Notes | Status |").replace(
            "| 1 | ✅ |", "| 1 | first wave | ✅ |")
        readme = readme.replace("## Waves\n\n| Wave | Notes | Status |\n|---|---|",
                                "## Waves\n\n| Wave | Notes | Status |\n|---|---|---|")
        result = self.run_check(readme)
        self.assertEqual((0, ""), (result.returncode, result.stdout))

    def test_missing_required_table(self):
        result = self.run_check(README.replace("## Tasks", "## Something else"))
        self.assertEqual(2, result.returncode)

    def test_invalid_separator(self):
        result = self.run_check(README.replace("|---|---|", "|not a separator|---|"))
        self.assertEqual(2, result.returncode)

    def test_escaped_pipe(self):
        result = self.run_check(README.replace("abc123", r"abc\|123"))
        self.assertEqual((0, ""), (result.returncode, result.stdout))

    def test_open_arrow_and_last_continuation_status(self):
        problems = PROBLEMS + (
            "- **[I1 · task Z]** status: closed\n"
            "  status: → tasks A, B\n")
        result = self.run_check(README.replace("| A | ✅ |", "| A | ⚠️ I1 |"), problems)
        self.assertEqual((0, ""), (result.returncode, result.stdout))

    def test_arrow_concerned_items(self):
        self.assert_rule("entry-all-done", problems=PROBLEMS + (
            "- **[I1 · review]** status: → task A\n"))

    def test_missing_concerned_item(self):
        result = self.run_check(problems=PROBLEMS + (
            "- **[I1 · task Z]** status: open\n"))
        self.assertEqual((0, ""), (result.returncode, result.stdout))

    def test_rerun_wave_exempt(self):
        result = self.run_check(README.replace("| 1 | ✅ |", "| 1 | ❌ re-run |"))
        self.assertEqual((0, ""), (result.returncode, result.stdout))

    def test_first_status_mark(self):
        result = self.run_check(README.replace("| A | ✅ |", "| A | ✅ (was ⚠️ I99) |"))
        self.assertEqual((0, ""), (result.returncode, result.stdout))

    def test_optional_problems(self):
        result = self.run_check(problems=None)
        self.assertEqual((0, ""), (result.returncode, result.stdout))


NIGHT = """# Night plan

- Plan: `plans/x/` · slug: `night-test` · tracking branch: `plan/night-test`

## Features

| ID | Slug | Title | Status | Waiting for | Merged |
|---|---|---|---|---|---|
| F1 | `one` | One | 🔄 | wave 2 | |
| F2 | `two` | Two | ⚠️ blocked I1 | I1 | |
| F3 | `three` | Three | ✅ merged | | abc123 |

## Waves

| Wave | File | Tasks | Status |
|---|---|---|---|
| 1 | `waves/w01.md` | A, B | ⚠️ I1 |
| 2 | `waves/w02.md` | C, D | ⬜ |
| 3 | `waves/w03.md` | E, G | ⬜ |

## Tasks

| ID | Slug | Feature | Wave | Complexity | Status |
|---|---|---|---|---|---|
| A | `a` | F1 | 1 | low | ✅ |
| B | `b` | F2 | 1 | medium | ⚠️ I1 |
| C | `c` | F1 | 2 | low | ⬜ |
| D | `d` | F2 | 2 | low | ⬜ |
| E | `e` | F1 | 3 | low | ⬜ |
| G | `g` | F2 | 3 | low | ⬜ |
"""
NIGHT_PROBLEMS = (
    "# Open problems\nNext ID: I2\n\n"
    "- **[I1 · wave 1 / task B / feature F2] red after two attempts** — status: open\n"
)
WAVE_FILES = {
    "waves/w01.md": (
        "# Wave 1\n\nDepends on: nothing.\n\n## Execution\n\n"
        "Started 2026-12-05 01:00.\n\nFinished 2026-12-05 01:30.\n"
    ),
    "waves/w02.md": "# Wave 2\n\nDepends on: nothing.\n\n## Execution\nFilled in by wave-run.\n",
    "waves/w03.md": "# Wave 3\n\nDepends on: F3 merged.\n\n## Execution\nFilled in by wave-run.\n",
}


class NightStatusTest(unittest.TestCase):
    def run_night(self, *args, readme=NIGHT, problems=NIGHT_PROBLEMS, wave_files=WAVE_FILES):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / "README.md").write_text(readme, encoding="utf-8")
            (folder / "problems.md").write_text(problems, encoding="utf-8")
            for filename, contents in wave_files.items():
                path = folder / filename
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(contents, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), directory, *args], capture_output=True,
                encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1"))
        if result.returncode != 2:
            self.assertEqual("", result.stderr)
        return result.returncode, result.stdout.splitlines()

    def parked_readme(self, waiting="morning — I1", mark="⏸"):
        return NIGHT.replace("⚠️ blocked I1 | I1", f"{mark} parked | {waiting}").replace(
            "| F2 | 2 | low | ⬜ |", "| F2 | 2 | low | ⏸ |").replace(
            "| F2 | 3 | low | ⬜ |", "| F2 | 3 | low | ⏸ |")

    def parked_failed_wave(self):
        return self.parked_readme().replace("| C, D | ⬜ |", "| C, D | ❌ |").replace(
            "| F1 | 2 | low | ⬜ |", "| F1 | 2 | low | ✅ |")

    def assert_rules(self, rules, result):
        code, lines = result
        self.assertEqual(1, code)
        self.assertEqual(rules, [line.split(": ", 2)[1] for line in lines])

    def test_clean(self):
        self.assertEqual((0, []), self.run_night())

    def test_parked_clean(self):
        for mark in ("⏸", "⏸️"):
            with self.subTest(mark=mark):
                self.assertEqual((0, []), self.run_night(readme=self.parked_readme(mark=mark)))

    def test_parked_fields(self):
        self.assert_rules(["parked-fields"], self.run_night(readme=self.parked_readme(waiting="I1")))

    def test_parked_fields_with_closed_entry(self):
        readme = self.parked_readme().replace("| A, B | ⚠️ I1 |", "| A, B | ✅ |").replace(
            "| F2 | 1 | medium | ⚠️ I1 |", "| F2 | 1 | medium | ✅ |")
        problems = NIGHT_PROBLEMS.replace("status: open", "status: fixed in abc (task X)")
        self.assert_rules(["parked-fields", "entry-names-closed"],
                          self.run_night(readme=readme, problems=problems))

    def test_parked_task(self):
        readme = NIGHT.replace("| F2 | 2 | low | ⬜ |", "| F2 | 2 | low | ⏸ |")
        self.assert_rules(["parked-task"], self.run_night(readme=readme))

    def test_outcome(self):
        expected = [
            "plan\tnight-test", "wave\t1\tproblem\t-", "wave\t2\ttodo\t-", "wave\t3\ttodo\t-",
            "feature\tF1\tactive\twave 2", "feature\tF2\tproblem\tI1", "feature\tF3\tdone\t-",
            "task\tA\tF1\t1\tdone", "task\tB\tF2\t1\tproblem", "task\tC\tF1\t2\ttodo",
            "task\tD\tF2\t2\ttodo", "task\tE\tF1\t3\ttodo", "task\tG\tF2\t3\ttodo",
            "entry\tI1\topen\tF2", "next\t2",
        ]
        self.assertEqual((0, expected), self.run_night("--outcome"))

    def test_stop_field(self):
        endings = {
            "red-after-merge": (
                "Stop red-after-merge: B stayed red — next: /wave-plan x\n\n"
                "Merged 2026-12-05 02:00: F3 abc123\n"
            ),
            "task-mode": "Waiting: task mode B — next: …\n",
        }
        for stop, ending in endings.items():
            with self.subTest(stop=stop):
                files = dict(WAVE_FILES)
                files["waves/w01.md"] += "\n" + ending
                code, lines = self.run_night("--outcome", wave_files=files)
                self.assertEqual(0, code)
                self.assertEqual(f"wave\t1\tproblem\t{stop}", lines[1])

    def test_next_and_park(self):
        readme = NIGHT.replace("| C, D | ⬜ |", "| C, D | ✅ |").replace(
            "| 2 | low | ⬜ |", "| 2 | low | ✅ |")
        for args, expected in (((), "3"), (("--park", "F1,F2"), "-"), (("--park", "F1"), "3")):
            with self.subTest(args=args):
                code, lines = self.run_night("--outcome", *args, readme=readme)
                self.assertEqual(0, code)
                self.assertEqual(f"next\t{expected}", lines[-1])

    def test_planned_entry(self):
        problems = NIGHT_PROBLEMS.replace("status: open", "status: → task X (wave 4)")
        code, lines = self.run_night("--outcome", problems=problems)
        self.assertEqual(0, code)
        self.assertIn("entry\tI1\tplanned\tF2", lines)
        self.assertEqual((0, ["ok"]), self.run_night("--gate", "2", problems=problems))

    def test_gate_open_problem(self):
        self.assertEqual((1, ["stop\topen-problems\tI1 (F2)"]), self.run_night("--gate", "2"))
        self.assertEqual((0, ["ok"]), self.run_night("--gate", "2", "--park", "F2"))

    def test_gate_earlier_wave_and_open_problem(self):
        expected = ["stop\tearlier-wave-open\twave 2: C, D", "stop\topen-problems\tI1 (F2)"]
        self.assertEqual((1, expected), self.run_night("--gate", "3"))

    def test_parked_exemption(self):
        self.assertEqual((0, ["ok"]), self.run_night("--gate", "3", readme=self.parked_failed_wave()))

    def test_no_exemption_without_unfinished_tasks(self):
        readme = NIGHT.replace("| C, D | ⬜ |", "| C, D | ❌ |").replace(
            "| 2 | low | ⬜ |", "| 2 | low | ✅ |")
        code, lines = self.run_night("--gate", "3", readme=readme)
        self.assertEqual(1, code)
        self.assertIn("stop\tearlier-wave-open\twave 2 is failed", lines)

    def test_feature_unmerged(self):
        readme = self.parked_failed_wave().replace("✅ merged | | abc123 |", "👀 review | review | |")
        expected = ["stop\tfeature-unmerged\tF3 is review"]
        self.assertEqual((1, expected), self.run_night("--gate", "3", readme=readme))

    def test_nothing_to_run(self):
        code, lines = self.run_night("--gate", "1")
        self.assertEqual(1, code)
        self.assertIn("stop\tnothing-to-run\twave 1 is problem", lines)
        expected = ["stop\tnothing-to-run\twave 2 has no task to run"]
        self.assertEqual((1, expected), self.run_night("--gate", "2", "--park", "F1", "F2"))

    def test_wave_running(self):
        readme = NIGHT.replace("| A, B | ⚠️ I1 |", "| A, B | 🔄 since 2026-12-05 01:00 |")
        code, lines = self.run_night("--gate", "2", readme=readme)
        self.assertEqual(1, code)
        self.assertIn("stop\twave-running\twave 1 is running", lines)

    def test_errors(self):
        for args in (("--gate", "9"), ("--park", "F1"), ("--outcome", "--gate", "2"), ("--base", "HEAD")):
            with self.subTest(args=args):
                self.assertEqual((2, []), self.run_night(*args))


if __name__ == "__main__":
    unittest.main()
