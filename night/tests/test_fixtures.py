import json
import sys

from support import CHECKER, RepoCase


class TestFixtures(RepoCase):
    def test_two_plans_use_real_checker_and_commit_in_attached_worktrees(self):
        main = self.git("rev-parse", "main")
        first = self.seed("first")
        second = self.seed("second", features=1)
        self.assertEqual(self.queue.read_text(encoding="utf-8").splitlines(), [first, second])

        for slug, folder, count in (("first", first, 2), ("second", second, 1)):
            checkout = self.wt / f"{slug}-plan"
            outcome = self.run_command(sys.executable, "-B", str(CHECKER), folder, "--outcome", cwd=checkout)
            self.assertIn(f"plan\t{slug}\n", outcome.stdout)
            self.assertIn("next\t1\n", outcome.stdout)
            self.assertEqual(sum(line.startswith("feature\t") for line in outcome.stdout.splitlines()), count)
            gate = self.run_command(sys.executable, "-B", str(CHECKER), folder, "--gate", "1", cwd=checkout)
            self.assertEqual(gate.stdout, "ok\n")

        feature_ref = "feat/first/F1-feature-1"
        feature_checkout = self.wt / "first-F1"
        self.git("worktree", "add", "-b", feature_ref, str(feature_checkout), "main")
        first_before = self.git("rev-parse", "plan/first")
        second_before = self.git("rev-parse", "plan/second")
        first_prompt = "Run wave 1\nPlan: first"
        second_prompt = "Run wave 1\nPlan: second"
        self.script([
            {"expect": first_prompt, "writes": {
                "plan/first": {f"{first}/history.md": "First wave\n"},
                f"refs/heads/{feature_ref}": {"feature-1.txt": "First feature\n"},
            }, "cost": 0.25},
            {"expect": second_prompt, "writes": {
                "plan/second": {f"{second}/history.md": "Second wave\n"},
            }},
            {"expect": "Run wave 2", "writes": {"plan/first": {"unexpected": "unexpected\n"}}},
        ])

        for probe in ("--version", "--help"):
            self.run_command("claude", probe)
        self.assertEqual(self.calls.read_text(encoding="utf-8"), "")
        self.assertFalse(self.scenario.with_suffix(".state").exists())

        for prompt, cost in ((first_prompt, 0.25), (second_prompt, 0.0)):
            result = self.run_command("claude", "-p", prompt, "--output-format", "json")
            self.assertEqual(json.loads(result.stdout)["total_cost_usd"], cost)

        first_after = self.git("rev-parse", "plan/first")
        rejected = self.run_command("claude", "-p", "prefix: Run wave 2", check=False)
        self.assertEqual(rejected.returncode, 2)
        self.assertIn("expected full prompt", rejected.stderr)
        self.assertEqual(self.git("rev-parse", "plan/first"), first_after)
        self.assertFalse((self.wt / "first-plan" / "unexpected").exists())

        records = [json.loads(line) for line in self.calls.read_text(encoding="utf-8").splitlines()]
        self.assertEqual([record["argv"] for record in records], [
            ["-p", first_prompt, "--output-format", "json"],
            ["-p", second_prompt, "--output-format", "json"],
            ["-p", "prefix: Run wave 2"],
        ])
        self.assertEqual(self.git("rev-parse", "plan/first^"), first_before)
        self.assertEqual(self.git("rev-parse", "plan/second^"), second_before)
        self.assertEqual(self.git("rev-parse", f"{feature_ref}^"), main)
        for checkout, filename, expected in (
            (self.wt / "first-plan", f"{first}/history.md", "First wave\n"),
            (self.wt / "second-plan", f"{second}/history.md", "Second wave\n"),
            (feature_checkout, "feature-1.txt", "First feature\n"),
        ):
            self.assertEqual((checkout / filename).read_text(encoding="utf-8"), expected)
            self.assertEqual(self.git("status", "--porcelain", cwd=checkout), "")

        self.assertEqual(self.git("rev-parse", "main"), main)
        self.assertEqual(self.git("rev-parse", "main", cwd=self.origin), main)
        self.assertEqual(self.git("status", "--porcelain"), "")
