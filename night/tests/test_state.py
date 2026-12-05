import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
FOLDER = "plans/2026-12-05-first/plan-3"
OTHER = "plans/2026-12-05-second"
OID = "1" * 40


@unittest.skipUnless(os.name == "posix" and shutil.which("bash") and shutil.which("python3"),
                     "requires Bash and POSIX directory fsync")
class StateTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.state = Path(temporary.name) / "2026-12-05.tsv"
        self.outcome = self.state.with_suffix(".outcome")

    def bash(self, script, success=True):
        env = dict(os.environ, TZ="UTC", NIGHT=str(ROOT / "night"),
                   STATE=str(self.state), OUTCOME=str(self.outcome),
                   FOLDER=FOLDER, OTHER=OTHER, OID=OID)
        result = subprocess.run(
            ["bash", "-euo", "pipefail", "-c", 'source "$NIGHT/state.sh"\n' + script],
            env=env, capture_output=True, text=True, check=False,
        )
        self.assertEqual(success, result.returncode == 0, result.stderr)
        return result

    def write_outcome(self, *rows):
        self.outcome.write_text(
            "".join("\t".join(row) + "\n" for row in rows), encoding="utf-8",
        )

    def init(self):
        self.bash('record init - 2026-12-05 "$OID" "/srv/app fingerprint"')

    def test_night_crosses_midnight(self):
        output = self.bash("""
            START=22:00 END=06:00
            for instant in '2026-12-05 21:59' '2026-12-05 22:00' \
                           '2026-12-06 01:00' '2026-12-06 06:00'; do
                window "$(date -d "$instant" +%s)" || echo "outside $?"
            done
        """).stdout.splitlines()
        self.assertEqual(["outside 1", "2026-12-05\t1796536800",
                          "2026-12-05\t1796536800", "outside 1"], output)

    def test_pending_cost_and_attempts_replay_by_folder(self):
        self.init()
        self.bash("""
            record begin-wave "$FOLDER" 1 "$OID" 'remaining=1000000'
            record cost "$FOLDER" 1 "$OID" 250000
            record end-wave "$FOLDER" 1 "$OID" 'verified'
            record begin-replan "$FOLDER" F1 "$OID" 'remaining=750000 entries=I1'
            record cost "$FOLDER" F1 "$OID" 500000
        """)
        result = self.bash("""
            load_state
            [[ ${TRIED[$FOLDER,F1]} == 1 && ! ${TRIED[$OTHER,F1]+yes} ]]
            [[ $PENDING == *$'\\tbegin-replan\\t'* ]]
            [[ $((1000000-SPENT)) == 250000 && $PENDING_COST == 500000 ]]
            [[ $INIT_BASE == "$OID" && $INIT_DETAIL == '/srv/app fingerprint' ]]
            printf '%s\\n' "$PENDING"
        """)
        self.assertIn(f"begin-replan\t{FOLDER}\tF1\t{OID}\tremaining=750000", result.stdout)
        saved = self.state.read_bytes()
        self.bash('record cost "$FOLDER" F1 "$OID" 1', success=False)
        self.assertEqual(saved, self.state.read_bytes())
        self.bash("""
            record end-replan "$FOLDER" F1 "$OID" 'stop interrupted: no proof'
            record begin-replan "$OTHER" F1 "$OID" 'remaining=250000 entries=I2'
            [[ -n ${TERMINAL[$FOLDER]} && ${TRIED[$OTHER,F1]} == 1 ]]
        """)

    def test_truncated_journal_blocks_load_and_append(self):
        self.init()
        truncated = self.state.read_bytes()[:-1]
        self.state.write_bytes(truncated)
        self.assertIn("truncated journal", self.bash("load_state", success=False).stderr)
        self.bash('record halt - - - "budget"', success=False)
        self.assertEqual(truncated, self.state.read_bytes())

    def test_numeric_order_planned_entries_and_final_park(self):
        self.init()
        self.write_outcome(
            ("plan", "first"), ("wave", "1", "problem", "-"), ("wave", "2", "todo", "-"),
            ("feature", "F1", "todo", "wave 2"), ("feature", "F10", "review", "review"),
            ("feature", "F2", "review", "review"), ("task", "A", "F1", "2", "todo"),
            ("entry", "I1", "planned", "F1"), ("entry", "I10", "open", "F10"),
            ("entry", "I2", "open", "F2"), ("entry", "I3", "open", "F2"), ("next", "2"),
        )
        select = 'choose "$FOLDER" "$OUTCOME"'
        self.assertEqual("replan\tF2\tI2,I3\n", self.bash(select).stdout)
        self.assertEqual("park\tF2\tI2,I3\n", self.bash("""
            record begin-replan "$FOLDER" F2 "$OID" 'entries=I2,I3'
            record end-replan "$FOLDER" F2 "$OID" 'unchanged'
        """ + select).stdout)
        self.assertEqual("replan\tF10\tI10\n", self.bash("""
            record park "$FOLDER" F2 "$OID" 'I2,I3 unchanged'
        """ + select).stdout)
        self.write_outcome(
            ("plan", "first"), ("wave", "2", "problem", "-"),
            ("feature", "F1", "review", "review"), ("feature", "F2", "review", "review"),
            ("entry", "I1", "planned", "F1"), ("entry", "I4", "open", "F1"), ("next", "-"),
        )
        self.assertEqual("park\tF1\tI4\n", self.bash("""
            record begin-replan "$FOLDER" F1 "$OID" 'entries=I1'
            record end-replan "$FOLDER" F1 "$OID" 'verified'
        """ + select).stdout)
        self.assertEqual("finish\t-\tparked\n", self.bash("""
            record park "$FOLDER" F1 "$OID" 'I4 new failure'
        """ + select).stdout)
        self.assertEqual("replan\tF1\tI4\n", self.bash('choose "$OTHER" "$OUTCOME"').stdout)

    def test_stop_before_next_and_ignore_superseded_stop(self):
        self.write_outcome(
            ("plan", "first"), ("wave", "1", "done", "historical"),
            ("wave", "2", "todo", "capability-missing"), ("feature", "F1", "todo", "-"),
            ("task", "A", "F1", "2", "todo"), ("next", "2"),
        )
        self.assertEqual("stop\t2\tcapability-missing\n",
                         self.bash('choose "$FOLDER" "$OUTCOME"').stdout)
        self.outcome.write_bytes(self.outcome.read_bytes().replace(b"capability-missing", b"-"))
        self.assertEqual("wave\t2\t-\n", self.bash('choose "$FOLDER" "$OUTCOME"').stdout)

    def test_park_union_and_escaped_reason(self):
        self.init()
        self.write_outcome(
            ("plan", "first"), ("wave", "3", "failed", "-"), ("wave", "4", "todo", "-"),
            ("feature", "F10", "parked", "-"), ("feature", "F2", "review", "-"),
            ("feature", "F1", "todo", "-"), ("task", "A", "F2", "3", "failed"),
            ("task", "B", "F1", "4", "todo"), ("next", "4"),
        )
        result = self.bash("""
            record park "$FOLDER" F2 "$OID" $'I2: 50%\\t\r\n'
            load_state
            [[ ${PARKED[$FOLDER,F2]} == "I2: 50%25%09%0D%0A" ]]
            choose "$FOLDER" "$OUTCOME"
        """)
        self.assertEqual("wave\t4\tF2,F10\n", result.stdout)

    def test_unknown_cost_and_stale_wave_do_not_repeat_an_attempt(self):
        self.init()
        self.bash("""
            record begin-wave "$FOLDER" 1 "$OID" 'remaining=1000000'
            record cost "$FOLDER" 1 "$OID" -
            [[ $PENDING_COST == "-" && $SPENT == 0 ]]
            record end-wave "$FOLDER" 1 "$OID" 'verified'
        """)
        self.write_outcome(
            ("plan", "first"), ("wave", "1", "todo", "-"), ("feature", "F1", "todo", "-"),
            ("task", "A", "F1", "1", "todo"), ("next", "1"),
        )
        self.assertEqual("stop\t1\twave-already-attempted\n",
                         self.bash('choose "$FOLDER" "$OUTCOME"').stdout)

    def test_malformed_outcome_returns_one_stop(self):
        self.outcome.write_bytes(b"plan\tfirst\nfeature\tF1\t\treview\nnext\t-\n")
        self.assertEqual("stop\t-\tmalformed-outcome\n",
                         self.bash('choose "$FOLDER" "$OUTCOME"').stdout)
