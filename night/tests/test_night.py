"""Whole nights over two queued plans, from the first wave to the pushed review branches.

The driver, Git and the plan checker are real. Claude is the scripted local fake
and origin is a local bare repository, so no test makes a live or paid call.
"""

import os
from pathlib import PurePosixPath
import re
import shlex
import shutil
import sys
import time
import unittest

from support import CHECKER, ROOT
import test_driver as driver
import test_session


SERVICE = ROOT / "night/wave-night.service"
TIMER = ROOT / "night/wave-night.timer"
CONFIG_EXAMPLE = ROOT / "night/night.conf.example"
QUEUE_EXAMPLE = ROOT / "night/queue.example"
INSTALL = "/opt/wave-method"
CONFIG = "/etc/wave-night/night.conf"
COMMAND = f"{INSTALL}/night/run.sh {CONFIG}"

WAVE_1_ITEMS = "wave 1 / task A / feature F1"
WAVE_3_ITEMS = "wave 3 / task C / feature F1"
PUBLISHED = (
    "refs/heads/plan/first", "refs/heads/feat/first/F1-feature-1", "refs/heads/feat/first/F2-feature-2",
    "refs/heads/plan/second", "refs/heads/feat/second/F1-feature-1",
)


def assignments(path):
    """The key=value lines of a unit file or of the example config."""
    lines = path.read_text(encoding="utf-8").splitlines()
    return dict(line.split("=", 1) for line in lines if re.match(r"\w+=", line))


def failed_again(text):
    """The fix in wave 3 has finished with the new entry I2 while I1 stays planned."""
    text = driver.edit(text, "| 3 | `", "⬜", "⚠️ I2")
    text = driver.edit(text, "| C |", "⬜", "⚠️ I2")
    return driver.edit(text, "| F1 |", "| ⚠️ I1 | wave 3 |", "| ⚠️ I2 | I2 |")


class ServiceExampleTests(unittest.TestCase):
    def test_the_examples_describe_one_installation(self):
        unit, timer, config = map(assignments, (SERVICE, TIMER, CONFIG_EXAMPLE))
        self.assertEqual(unit["ExecStart"], COMMAND)
        self.assertTrue(os.access(ROOT / "night/run.sh", os.X_OK))
        self.assertTrue((ROOT / "night/run.sh").read_bytes().startswith(b"#!/usr/bin/env bash\n"))
        self.assertIn(f"bash {COMMAND}", CONFIG_EXAMPLE.read_text(encoding="utf-8"))
        cron = [line for line in TIMER.read_text(encoding="utf-8").splitlines() if "  wave-night  " in line]
        self.assertEqual([line.endswith(COMMAND) for line in cron], [True, True], cron)
        for path in (config["QUEUE"], unit["EnvironmentFile"]):
            self.assertEqual(PurePosixPath(path).parent, PurePosixPath(CONFIG).parent, path)
        self.assertEqual(
            {key: unit[key] for key in ("Type", "User", "NoNewPrivileges", "KillMode", "TimeoutStartSec")},
            {"Type": "oneshot", "User": "wave-night", "NoNewPrivileges": "yes",
             "KillMode": "control-group", "TimeoutStartSec": "infinity"},
        )
        self.assertEqual(timer["OnCalendar"], f"*-*-* {config['START']}:00")
        self.assertEqual((timer["Unit"], timer["Persistent"], timer["OnBootSec"]),
                         (SERVICE.name, "true", "2min"))
        self.assertLessEqual(
            {"REPO", "QUEUE", "STATE_DIR", "REPORT_DIR", "PATH", "CHECK", "MODEL", "REPLAN_MODEL",
             "START", "END", "CALL_SECONDS", "MAX_TASKS", "BUDGET_USD", "GUARD_EXTRA"}, config.keys(),
        )


class _DriverFixture(driver.DriverTests):
    """The service doubles and helpers of the driver tests, without their cases."""


# test_driver runs those cases itself.
for _case in unittest.defaultTestLoader.getTestCaseNames(driver.DriverTests):
    setattr(_DriverFixture, _case, None)


class NightTests(_DriverFixture):
    """Plan first has features F1 and F2, plan second has one feature."""

    def setUp(self):
        super().setUp()
        self.first = self.plan("first", 2)
        self.second = self.plan("second")
        self.main = self.tip("main")
        # Neither a task branch nor a tag may reach origin.
        self.git("branch", "task/first/F1-w1-A", "main")
        self.git("tag", "local-only", "main")
        self.broken = driver.failed(self.read("first", self.first), "I1")
        self.planned = driver.replanned(self.broken, "I1", ["C"])
        self.reviewed = driver.ready(self.planned, 2)

    # The scripted calls of a night, in queue order.

    def wave_1(self, **outcome):
        """Wave 1 of the first plan leaves I1 open on F1."""
        return driver.step(driver.run_prompt(self.first, 1), {
            "plan/first": {
                f"{self.first}/README.md": self.broken,
                f"{self.first}/problems.md": driver.problem_log(("I1", WAVE_1_ITEMS, "open")),
            },
            "feat/first/F1-feature-1": {"feature-1.txt": "broken\n"},
        }, **outcome)

    def replan(self, **outcome):
        """The re-plan of F1 appends wave 3 after the wave of F2."""
        return driver.step(driver.replan_prompt(self.first, "F1"), {"plan/first": {
            f"{self.first}/README.md": self.planned,
            f"{self.first}/waves/w03.md": driver.fix_wave(["C"]),
            f"{self.first}/problems.md": driver.problem_log(("I1", WAVE_1_ITEMS, "→ task C (wave 3)")),
        }}, **outcome)

    def wave_2(self, text=None, park="", **outcome):
        """F2 of the first plan reaches review."""
        return driver.step(driver.run_prompt(self.first, 2, park), {
            "plan/first": {f"{self.first}/README.md": text or self.reviewed},
            "feat/first/F2-feature-2": {"feature-2.txt": "two\n"},
        }, **outcome)

    def wave_3_fails(self, **outcome):
        """The fix of F1 fails with the new entry I2."""
        log = driver.problem_log(("I1", WAVE_1_ITEMS, "→ task C (wave 3)"), ("I2", WAVE_3_ITEMS, "open"))
        return driver.step(driver.run_prompt(self.first, 3), {
            "plan/first": {f"{self.first}/README.md": failed_again(self.reviewed),
                           f"{self.first}/problems.md": log},
            "feat/first/F1-feature-1": {"fix-c.txt": "still broken\n"},
        }, **outcome)

    def wave_3_closes(self):
        """The fix closes I1 and F1 reaches review."""
        return driver.step(driver.run_prompt(self.first, 3), {
            "plan/first": {f"{self.first}/README.md": driver.fixed(self.reviewed, "I1"),
                           f"{self.first}/problems.md": driver.problem_log()},
            "feat/first/F1-feature-1": {"fix-c.txt": "fixed\n"},
        })

    def second_wave(self):
        """The only wave of the second plan brings its feature to review."""
        text = driver.ready(self.read("second", self.second), 1)
        return driver.step(driver.run_prompt(self.second, 1), {
            "plan/second": {f"{self.second}/README.md": text},
            "feat/second/F1-feature-1": {"feature-1.txt": "second\n"},
        })

    def five_calls(self):
        return [self.wave_1(), self.replan(), self.wave_2(), self.wave_3_fails(), self.second_wave()]

    def five_prompts(self):
        return [
            driver.run_prompt(self.first, 1), driver.replan_prompt(self.first, "F1"),
            driver.run_prompt(self.first, 2), driver.run_prompt(self.first, 3),
            driver.run_prompt(self.second, 1),
        ]

    def night(self, steps, code):
        """Run a night that must make exactly the scripted calls."""
        self.script(steps)
        result = self.drive()
        self.assert_exit(result, code)
        self.assertEqual(self.prompts(), [call["expect"] for call in steps], result.stderr)
        return result

    # What a night leaves behind.

    def decisions(self):
        return [row for row in self.journal() if row[0] != "push"]

    def finished(self):
        return {row[1]: row[4] for row in self.rows("finish")}

    def assert_features(self, first, second):
        """Feature statuses as the real checker reads them from the tracking checkouts."""
        for slug, folder, expected in (("first", self.first, first), ("second", self.second, second)):
            checkout = self.wt / f"{slug}-plan" / folder
            outcome = self.run_command(sys.executable, "-B", str(CHECKER), str(checkout), "--outcome")
            rows = [line.split("\t") for line in outcome.stdout.splitlines()]
            self.assertEqual({row[1]: row[2] for row in rows if row[0] == "feature"}, expected, slug)

    def assert_origin(self):
        """Origin holds the unchanged main, both plans with their features and nothing else."""
        listed = self.git("for-each-ref", "--format=%(refname) %(objectname)", cwd=self.origin)
        expected = {ref: self.tip(ref) for ref in PUBLISHED}
        expected["refs/heads/main"] = self.main
        self.assertEqual(dict(line.split() for line in listed.splitlines()), expected)
        self.assertEqual({(row[2], row[4]) for row in self.rows("push")}, {(ref, "ok") for ref in PUBLISHED})
        self.assert_main(self.main)

    def assert_no_live_call(self):
        """Every begun call reached the fake, the first Claude on the configured PATH."""
        self.assertEqual(shutil.which("claude", path=self.path), str(self.bin / "claude"))
        self.assertEqual(self.git("remote", "get-url", "--push", "origin"), str(self.origin))
        begun = [row for row in self.journal() if row[0].startswith("begin-")]
        self.assertEqual(len(self.prompts()), len(begun))

    def assert_restart_changes_nothing(self, code):
        """A restart in the same night adds no call and no decision."""
        before = self.prompts(), self.decisions()
        result = self.drive()
        self.assert_exit(result, code)
        self.assertEqual((self.prompts(), self.decisions()), before, result.stderr)
        self.assert_origin()
        return result

    def assert_parked_night(self, result):
        """One re-plan, F1 of the first plan parked and the two other features in review."""
        self.assert_exit(result, 1)
        self.assertEqual(self.prompts(), self.five_prompts(), result.stderr)
        self.assertEqual([row[1:3] for row in self.rows("begin-replan")], [[self.first, "F1"]])
        [park] = self.rows("park")
        self.assertEqual(park[1:3], [self.first, "F1"])
        self.assertTrue(park[4].startswith("entries=I2:"), park[4])
        self.assertEqual(self.finished(), {self.first: "parked", self.second: "review"})
        self.assertIn(f"{self.first}: parked F1:", result.stderr)
        self.assertIn(f"{self.second}: ready for review", result.stderr)
        self.assertNotIn("all queued plans are ready", result.stderr)
        # Git still shows the failure: with no further wave, only the night journal holds the park.
        self.assert_features({"F1": "problem", "F2": "review"}, {"F1": "review"})
        self.assert_origin()
        self.assert_no_live_call()

    # Acceptance test 4 and its variants.

    def test_two_plans(self):
        self.report_dir = self.root / "reports"
        self.report_dir.mkdir()
        self.configure(REPORT_DIR=shlex.quote(str(self.report_dir)))
        self.script(self.five_calls())
        result = self.drive()
        self.assert_parked_night(result)
        self.assertTrue(any(line.startswith("night report: # Night ") for line in result.stderr.splitlines()))
        self.assertEqual([argv[3] for argv in self.argv()], ["sonnet", "opus", "sonnet", "sonnet", "sonnet"])
        self.assertEqual([row[0] for row in self.decisions()], [
            "init", "begin-wave", "cost", "end-wave", "begin-replan", "cost", "end-replan",
            "begin-wave", "cost", "end-wave", "begin-wave", "cost", "end-wave", "park", "finish",
            "begin-wave", "cost", "end-wave", "finish",
        ])
        [journal] = self.state_dir.glob("*.tsv")
        report = self.report_dir / journal.with_suffix(".md").name
        self.assertEqual(list(self.report_dir.iterdir()), [report])
        lines = report.read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], f"# Night {journal.stem}: needs attention")
        self.assertEqual(next(line for line in lines if line.startswith("## ")), "## Needs you")
        first_item = next(line for line in lines[lines.index("## Needs you"):] if line.startswith("- "))
        self.assertIn("**F1 ", first_item)
        self.assertIn(f"`{self.first}`", first_item)
        self.assertIn("I2", first_item)
        review = lines[lines.index("## Ready for review"):lines.index("## Did not start")]
        for feature, folder in (("F2", self.first), ("F1", self.second)):
            self.assertTrue(any(line.startswith(f"### {feature} ") and line.endswith(f"`{folder}`")
                                for line in review), review)

        result = self.assert_restart_changes_nothing(1)
        self.assertIn(f"{self.first}: parked F1:", result.stderr)
        self.assertEqual(list(self.report_dir.iterdir()), [report])
        self.assertEqual(report.read_text(encoding="utf-8").splitlines()[0], lines[0])

    def test_two_plans_succeed_when_started_as_the_service_examples_show(self):
        """The fix closes I1. Only host paths, the check and the window differ from the examples."""
        self.conf.write_text(CONFIG_EXAMPLE.read_text(encoding="utf-8"), encoding="utf-8")
        self.report_dir = self.root / "reports"
        self.report_dir.mkdir()
        self.configure(REPO=shlex.quote(str(self.repo)), QUEUE=shlex.quote(str(self.queue)),
                       STATE_DIR=shlex.quote(str(self.state_dir)), PATH=shlex.quote(self.path),
                       REPORT_DIR=shlex.quote(str(self.report_dir)),
                       CHECK="(git status --porcelain)")
        self.script([self.wave_1(), self.replan(), self.wave_2(), self.wave_3_closes(), self.second_wave()])
        program, config = assignments(SERVICE)["ExecStart"].split()
        self.assertEqual(config, CONFIG)

        def service():
            # No shell profile: Claude and node come from the PATH in the config.
            return self.run_command(program.replace(INSTALL, str(ROOT), 1), str(self.conf),
                                    check=False, PATH="/usr/bin:/bin")

        # The shipped queue passes validation as it is; a closed window then launches nothing.
        self.queue.write_text(QUEUE_EXAMPLE.read_text(encoding="utf-8"), encoding="utf-8")
        self.window(2, 3)
        result = service()
        self.assert_exit(result, 0)
        self.assertIn("outside the night window", result.stderr)
        self.assertEqual(self.prompts(), [])

        comments = [line for line in QUEUE_EXAMPLE.read_text(encoding="utf-8").splitlines()
                    if line.startswith("#")]
        self.queue.write_text("\n".join([*comments, self.first, self.second]) + "\n", encoding="utf-8")
        self.window(-1, -2)
        result = service()
        self.assert_exit(result, 0)
        self.assertIn("all queued plans are ready for review", result.stderr)
        self.assertEqual(self.prompts(), self.five_prompts(), result.stderr)
        self.assertEqual(len(self.rows("begin-replan")), 1)
        self.assertEqual(self.rows("park") + self.rows("stop"), [])
        self.assertEqual(self.finished(), {self.first: "review", self.second: "review"})
        self.assertEqual({argv[argv.index("--max-budget-usd") + 1] for argv in self.argv()}, {"10.000000"})
        self.assert_features({"F1": "review", "F2": "review"}, {"F1": "review"})
        self.assert_origin()
        self.assert_no_live_call()
        self.assert_restart_changes_nothing(0)
        [journal] = self.state_dir.glob("*.tsv")
        [report] = self.report_dir.iterdir()
        self.assertEqual(report.name, journal.with_suffix(".md").name)
        self.assertEqual(report.read_text(encoding="utf-8").splitlines()[0],
                         f"# Night {journal.stem}: all queued plans are ready for review")

    def test_missing_report_directory_turns_success_into_attention(self):
        self.report_dir = self.root / "reports"
        self.configure(REPORT_DIR=shlex.quote(str(self.report_dir)))
        self.script([self.wave_1(), self.replan(), self.wave_2(), self.wave_3_closes(), self.second_wave()])
        result = self.drive()
        self.assert_exit(result, 1)
        self.assertIn("the morning report could not be written", result.stderr)
        [journal] = self.state_dir.glob("*.tsv")
        self.assertIn(f"night report: # Night {journal.stem}: all queued plans are ready for review",
                      result.stderr)
        self.assertFalse(self.report_dir.exists())

    def test_two_plans_when_the_fix_wave_records_a_stop(self):
        """A recorded stop ends its plan despite a cheerful result, and the queue goes on."""
        record = "\nFinished 2026-01-01 22:01.\nStop capability-missing: task C needs task mode — next: day\n"
        stopped = driver.step(
            driver.run_prompt(self.first, 3),
            {"plan/first": {f"{self.first}/waves/w03.md": driver.fix_wave(["C"]) + record}},
            result="Everything is finished and ready!",
        )
        self.night([self.wave_1(), self.replan(), self.wave_2(), stopped, self.second_wave()], 1)
        self.assertEqual(self.rows("park"), [])
        [stop] = self.rows("stop")
        self.assertEqual(stop[1:3], [self.first, "3"])
        self.assertTrue(stop[4].startswith("capability-missing:"), stop[4])
        self.assertEqual(self.finished(), {self.second: "review"})
        self.assert_features({"F1": "problem", "F2": "review"}, {"F1": "review"})
        self.assert_origin()
        self.assert_no_live_call()
        self.assert_restart_changes_nothing(1)

    def test_two_plans_with_a_replan_that_commits_nothing(self):
        """The rejected re-plan consumes the attempt, and the next wave carries the park."""
        parked = driver.edit(driver.ready(self.broken, 2), "| F1 |",
                             "| ⚠️ I1 | I1 |", "| ⏸ parked | morning — I1 |")
        unchanged = driver.step(driver.replan_prompt(self.first, "F1"), result="The re-plan limit stops this.")
        self.night([self.wave_1(), unchanged, self.wave_2(parked, park="F1"), self.second_wave()], 1)
        [end] = self.rows("end-replan")
        self.assertTrue(end[4].startswith(f"rejected result={end[3]} "), end[4])
        [park] = self.rows("park")
        self.assertEqual(park[1:3], [self.first, "F1"])
        self.assertIn("the re-plan made no change", park[4])
        self.assertEqual(self.finished(), {self.first: "parked", self.second: "review"})
        self.assertFalse((self.wt / "first-plan" / self.first / "waves/w03.md").exists())
        self.assert_features({"F1": "parked", "F2": "review"}, {"F1": "review"})
        self.assert_origin()
        self.assert_no_live_call()
        self.assert_restart_changes_nothing(1)

    def test_two_plans_resumed_after_two_reboots(self):
        """Reboots after the re-plan commit and after the failed fix replay nothing."""
        self.script(self.five_calls())
        self.reboot_during_call(2)
        self.assertEqual(self.decisions()[-1][0], "begin-replan")
        self.reboot_during_call(4)
        self.assertEqual(self.decisions()[-1][0], "begin-wave")
        self.assertEqual(self.rows("park"), [])
        self.assert_parked_night(self.drive())
        waves = [[self.first, "1"], [self.first, "2"], [self.first, "3"], [self.second, "1"]]
        for event in ("begin-wave", "end-wave"):
            self.assertEqual([row[1:3] for row in self.rows(event)], waves, event)
        [end] = self.rows("end-replan")
        self.assertTrue(end[4].startswith("verified "), end[4])
        self.assert_restart_changes_nothing(1)

    def test_two_plans_that_share_one_budget(self):
        """The re-plan spends from the night's cap, which runs out before the second plan."""
        self.configure(BUDGET_USD="1.00")
        self.script([self.wave_1(cost=0.25), self.replan(cost=0.5), self.wave_2(cost=0.1),
                     self.wave_3_fails(cost=0.15)])
        result = self.drive()
        self.assert_exit(result, 1)
        self.assertEqual(self.prompts(), self.five_prompts()[:4], result.stderr)
        self.assertEqual([argv[argv.index("--max-budget-usd") + 1] for argv in self.argv()],
                         ["1.000000", "0.750000", "0.250000", "0.150000"])
        self.assertEqual([row[1:3] for row in self.rows("park")], [[self.first, "F1"]])
        [halt] = self.rows("halt")
        self.assertTrue(halt[4].startswith("budget:"), halt[4])
        [skip] = self.rows("skip")
        self.assertEqual(skip[1:3], [self.second, "1"])
        self.assertEqual(self.finished(), {self.first: "parked"})
        self.assert_features({"F1": "problem", "F2": "review"}, {"F1": "todo"})
        self.assert_origin()
        self.assert_no_live_call()
        self.assert_restart_changes_nothing(1)

    # Real containment, with only Claude and node replaced.

    def use_real_isolation(self):
        """Replace the bubblewrap and socat doubles with the installed tools, or skip."""
        test_session.SessionTests.require_isolation(self)
        if not shutil.which("socat", path="/usr/local/bin:/usr/bin:/bin"):
            self.skipTest("socat is missing")
        for name in ("bwrap", "socat"):
            (self.bin / name).unlink()
        # The box mounts the system Python, so the doubles must not depend on another one.
        for name in ("claude", "claude.scripted", "python"):
            double = self.bin / name
            text = double.read_text(encoding="utf-8").replace(sys.executable, "/usr/bin/python3")
            double.write_text(text, encoding="utf-8")
        # Only the box has this directory, so a passing check proves where it ran.
        self.configure(CHECK="(test -d /tmp/wave-home)")

    def test_two_plans_inside_real_isolation(self):
        """The same night with real containment around the probe, the check and each call."""
        self.use_real_isolation()
        self.script(self.five_calls())
        self.assert_parked_night(self.drive())
        self.assertFalse(self.bwrap_calls.exists())

    def test_a_timed_out_call_inside_real_isolation_leaves_no_process(self):
        """The time limit ends the whole sandbox, and the next plan still gets its call."""
        self.use_real_isolation()
        self.configure(CALL_SECONDS="5")
        slow = driver.step(driver.run_prompt(self.first, 1), sleep=90)
        started = time.monotonic()
        self.night([slow, self.second_wave()], 1)
        self.assertLess(time.monotonic() - started, 60)
        self.assert_no_survivors()
        [stop] = self.rows("stop")
        self.assertEqual(stop[1:3], [self.first, "1"])
        self.assertTrue(stop[4].startswith("timeout:"), stop[4])
        self.assertEqual(self.finished(), {self.second: "review"})
        self.assert_origin()
        self.assert_no_live_call()


if __name__ == "__main__":
    unittest.main()
