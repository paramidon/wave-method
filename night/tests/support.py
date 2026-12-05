"""Local Git and process fixtures shared by the night driver tests."""

import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
CHECKER = ROOT / "skills/wave-plan/scripts/status_check.py"
LINUX_TOOLS = sys.platform.startswith("linux") and shutil.which("bash") and shutil.which("flock")


@unittest.skipUnless(LINUX_TOOLS, "requires Linux, bash and flock")
class RepoCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="wave-night-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / "project"
        self.origin = self.root / "origin.git"
        self.conf = self.root / "night.conf"
        self.queue = self.root / "queue"
        self.wt = self.root / "project.worktrees"
        self.state_dir = self.root / "state"
        self.bin = self.root / "bin"
        home = self.root / "home"
        for directory in (self.wt, self.state_dir, self.bin, home):
            directory.mkdir()

        self.calls = self.wt / "claude.calls"
        self.scenario = self.wt / "claude.json"
        self.bwrap_calls = self.wt / "bwrap.calls"
        self.path = os.pathsep.join((str(self.bin), "/usr/local/bin", "/usr/bin", "/bin"))
        self.env = {
            "PATH": self.path,
            "HOME": str(home),
            "XDG_CONFIG_HOME": str(home / ".config"),
            "LANG": "C.UTF-8",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_ALLOW_PROTOCOL": "file",
            "ANTHROPIC_API_KEY": "test-key",
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        self.git("init", "--bare", "--initial-branch=main", str(self.origin), cwd=self.root)
        self.git("clone", str(self.origin), str(self.repo), cwd=self.root)
        self.git("config", "user.name", "Night test")
        self.git("config", "user.email", "night@example.test")
        self.git("commit", "--allow-empty", "-m", "Initialize project")
        self.git("push", "-u", "origin", "main")

        self.install_tools()
        self.queue.touch()
        self.conf.write_text(
            f"REPO={shlex.quote(str(self.repo))}\n"
            f"QUEUE={shlex.quote(str(self.queue))}\n"
            f"STATE_DIR={shlex.quote(str(self.state_dir))}\n"
            "REPORT_DIR=\n"
            f"PATH={shlex.quote(self.path)}\n"
            "CHECK=(git status --porcelain)\n"
            "MODEL=sonnet\n"
            "REPLAN_MODEL=opus\n"
            "START=00:00\n"
            "END=23:59\n"
            "CALL_SECONDS=10\n"
            "MAX_TASKS=3\n"
            "BUDGET_USD=\n"
            "GUARD_EXTRA=()\n",
            encoding="utf-8",
        )

    def run_command(self, *args, cwd=None, check=True, **env):
        return subprocess.run(
            args, cwd=self.repo if cwd is None else cwd, env={**self.env, **env},
            stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
            check=check, timeout=60,
        )

    def git(self, *args, cwd=None):
        return self.run_command("git", *args, cwd=cwd).stdout.rstrip("\n")

    def install_tools(self):
        claude = self.bin / "claude"
        variables = {
            "FAKE_CLAUDE_SCENARIO": self.scenario,
            "FAKE_CLAUDE_CALLS": self.calls,
            "FAKE_CLAUDE_REPO": self.repo,
        }
        exports = "".join(f"export {key}={shlex.quote(str(value))}\n" for key, value in variables.items())
        claude.write_text(
            "#!/bin/sh\n" + exports
            + f"exec {shlex.quote(sys.executable)} -B "
            + f"{shlex.quote(str(Path(__file__).with_name('fake_claude.py')))} \"$@\"\n",
            encoding="utf-8",
        )
        node = self.bin / "node"
        node.write_text("#!/bin/sh\nprintf '%s\\n' 'v22.0.0'\n", encoding="utf-8")
        bwrap = self.bin / "bwrap"
        bwrap.write_text(
            f"#!{sys.executable}\n"
            "import json, os, sys\n"
            "args = sys.argv[1:]\n"
            f"with open({str(self.bwrap_calls)!r}, 'a', encoding='utf-8') as log:\n"
            "    log.write(json.dumps(args) + '\\n')\n"
            "if args in (['--version'], ['--help']):\n"
            "    print('bubblewrap (test double)')\n"
            "    sys.exit(0)\n"
            "if '--' not in args or args[-1] == '--':\n"
            "    sys.exit('fake bwrap: expected -- followed by a command')\n"
            "inner = args[args.index('--') + 1:]\n"
            "os.execvp(inner[0], inner)\n",
            encoding="utf-8",
        )
        for executable in (claude, node, bwrap):
            executable.chmod(0o755)

    def seed(self, slug, features=2) -> str:
        folder = f"plans/2026-01-01-{slug}"
        branch = f"plan/{slug}"
        checkout = self.wt / f"{slug}-plan"
        self.git("worktree", "add", "-b", branch, str(checkout), "main")
        plan = checkout / folder
        (plan / "waves").mkdir(parents=True)

        feature_rows = []
        wave_rows = []
        task_rows = []
        for number in range(1, features + 1):
            feature = f"F{number}"
            task = chr(ord("A") + number - 1)
            wave = f"waves/w{number:02}.md"
            feature_rows.append(
                f"| {feature} | {bt('feature-' + str(number))} | Feature {number} | P{number} "
                f"| {task} ({number}) | Changes committed | ⬜ | wave {number} | | |"
            )
            wave_rows.append(f"| {number} | {bt(wave)} | {task} | ⬜ |")
            task_rows.append(f"| {task} | {bt('task-' + str(number))} | {feature} | {number} | low | ⬜ |")
            (plan / wave).write_text(
                f"# Wave {number}\n\n## Tasks\n\n"
                "| ID | Slug | Feature | Complexity | P | After | Needs | Files |\n"
                "|---|---|---|---|---|---|---|---|\n"
                f"| {task} | {bt('task-' + str(number))} | {feature} | low | P{number} | — | — | "
                f"{bt('feature-' + str(number) + '.txt')} |\n\n"
                "Depends on: nothing.\n\n## Execution\n",
                encoding="utf-8",
            )
        (plan / "README.md").write_text(
            f"# {slug}\n\n"
            f"- Plan: {bt(folder + '/')} · slug: {bt(slug)} · tracking branch: {bt(branch)}"
            f" · created 2026-01-01 · base: {self.git('rev-parse', '--short', 'main')}\n"
            "- Re-plans: none\n\n"
            "## Features\n\n"
            "| ID | Slug | Title | P | Tasks (wave) | Done when | Status | Waiting for | Branch | Merged |\n"
            "|---|---|---|---|---|---|---|---|---|---|\n"
            + "\n".join(feature_rows) + "\n\n"
            "## Waves\n\n"
            "| Wave | File | Tasks | Status |\n"
            "|---|---|---|---|\n"
            + "\n".join(wave_rows) + "\n\n"
            "## Tasks\n\n"
            "| ID | Slug | Feature | Wave | Complexity | Status |\n"
            "|---|---|---|---|---|---|\n"
            + "\n".join(task_rows) + "\n",
            encoding="utf-8",
        )
        self.git("add", "--", folder, cwd=checkout)
        self.git("commit", "-m", f"Seed {slug} plan", cwd=checkout)
        self.git("push", "-u", "origin", branch, cwd=checkout)
        with self.queue.open("a", encoding="utf-8") as queue:
            queue.write(folder + "\n")
        return folder

    def script(self, steps):
        self.scenario.write_text(json.dumps(list(steps)), encoding="utf-8")
        self.scenario.with_suffix(".state").unlink(missing_ok=True)
        self.calls.write_text("", encoding="utf-8")

    def drive(self, **env) -> subprocess.CompletedProcess:
        return self.run_command(
            shutil.which("bash"), str(ROOT / "night/run.sh"), str(self.conf), check=False, **env,
        )


def bt(value):
    return chr(96) + value + chr(96)
