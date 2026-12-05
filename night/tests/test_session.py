"""Exercise session transport with doubles and real Linux mounts when available."""

import json
import os
from pathlib import Path
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest

NIGHT = Path(__file__).resolve().parents[1]
LINUX_USER = sys.platform == "linux" and os.geteuid() != 0
BOOTSTRAP = """
set -uo pipefail
ROOT=$1 NIGHT=$2 REPO=$3 WT=$REPO.worktrees PATH=$4 CALL_SECONDS=10
export PATH ANTHROPIC_API_KEY=fake-key CLAUDE_CODE_OAUTH_TOKEN=ignored-token
export WAVE_SESSION_TEST_SECRET=never-inherit
CHECK=( bash check )
source "$NIGHT/session.sh"
shift 4
"""

CLAUDE = """#!/usr/bin/env python3
import json
import os
from pathlib import Path
import sys
import time

args = sys.argv[1:]
assert not sys.stdin.read()
assert "WAVE_SESSION_TEST_SECRET" not in os.environ
if "--version" in args or "--help" in args:
    assert "ANTHROPIC_API_KEY" not in os.environ
    with Path("probes").open("a") as stream:
        print(args[-1], file=stream)
    if "--version" in args:
        print("2.1.326 (Claude Code)")
    else:
        print("--print --output-format --permission-mode --model --max-budget-usd "
              "--plugin-dir --setting-sources --strict-mcp-config --settings --add-dir")
    sys.exit()
assert os.environ["ANTHROPIC_API_KEY"] == "fake-key"
assert "CLAUDE_CODE_OAUTH_TOKEN" not in os.environ
with Path("calls").open("a") as stream:
    print(json.dumps([os.getpid(), args]), file=stream)
prompt = args[args.index("-p") + 1]
if prompt == "timeout":
    time.sleep(30)
if prompt == "auth":
    print("Unauthorized", file=sys.stderr)
    sys.exit(1)
if prompt == "limit":
    print('{"api_error_status":429}')
    sys.exit(1)
denials = [{"tool_name": "Bash"}] if prompt == "denial" else []
print(json.dumps(dict(type="result", subtype="success", is_error=False,
                      result="a report", permission_denials=denials,
                      total_cost_usd=0.0000001)))
"""

BWRAP = """#!/usr/bin/env python3
import os
from pathlib import Path
import sys

args = sys.argv[1:]
if args == ["--version"]:
    print("bubblewrap test double")
    sys.exit()
if Path(__file__).with_name("refuse").exists():
    sys.exit(1)
cwd = Path(args[args.index("--chdir") + 1])
with (cwd / "mounts").open("a") as stream:
    print(" ".join(args[:args.index("--")]), file=stream)
command = args[args.index("--") + 1:]
if command[:2] == ["bash", "-c"]:
    # The real mount test below checks this shell script's assumptions.
    assert "--unshare-net" in args
    for tool in ("node", "socat", "python", "python3"):
        assert any((Path(path) / tool).exists() for path in os.environ["PATH"].split(":"))
    sys.exit()
os.chdir(cwd)
os.execvp(command[0], command)
"""


class ResultTests(unittest.TestCase):
    def classify(self, code, output="", errors=""):
        with tempfile.TemporaryDirectory() as directory:
            stderr = Path(directory) / "stderr"
            stderr.write_text(errors, encoding="utf-8")
            call = subprocess.run(
                [sys.executable, "-I", str(NIGHT / "result.py"), str(code), str(stderr)],
                input=output, text=True, capture_output=True, check=True,
            )
        return call.stdout

    def test_transport_and_cost(self):
        success = ('{"type":"result","subtype":"success","is_error":false,'
                   '"result":"Stop auth: a report","total_cost_usd":0.0000001}')
        cases = [
            (0, success, "", "ok\t1\n"),
            (0, "{}\n" + success + "\n{}", "", "ok\t1\n"),
            (124, "", "", "timeout\t-\n"),
            (137, "", "", "timeout\t-\n"),
            (1, '{"api_error_status":401}', "", "auth\t-\n"),
            (1, "", "Received 429 from server", "limit\t-\n"),
            (0, success[:-1] + ',"permission_denials":[{}]}', "", "error\t1\n"),
            (0, success.replace("0.0000001", "NaN"), "", "ok\t-\n"),
            (0, success.replace("0.0000001", "0"), "", "ok\t0\n"),
            (0, success.replace("0.0000001", "1.00000000000000000000000000001"),
             "", "ok\t1000001\n"),
            (0, success.replace("false", "null"), "", "error\t1\n"),
        ]
        for code, output, errors, expected in cases:
            with self.subTest(code=code, output=output, errors=errors):
                self.assertEqual(self.classify(code, output, errors), expected)

    def test_static_permissions(self):
        settings = json.loads((NIGHT / "permissions.json").read_text(encoding="utf-8"))
        sandbox = settings["sandbox"]
        for key in ("enabled", "failIfUnavailable"):
            self.assertIs(sandbox[key], True)
        for key in ("allowUnsandboxedCommands", "autoAllowBashIfSandboxed",
                    "enableWeakerNetworkIsolation", "enableWeakerNestedSandbox"):
            self.assertIs(sandbox[key], False)
        self.assertEqual(sandbox["excludedCommands"], [])
        self.assertEqual(sandbox["network"]["allowedDomains"], [])
        self.assertIs(sandbox["network"]["allowLocalBinding"], False)
        self.assertIs(settings["disableAllHooks"], True)
        self.assertIs(settings["disableClaudeAiConnectors"], True)
        denied = settings["permissions"]["deny"]
        for tool in ("sudo", "su", "doas", "apt", "apt-get", "dpkg", "dnf",
                     "yum", "apk", "pacman", "brew", "pip", "pip3", "python -m pip",
                     "python3 -m pip", "uv", "npm", "npx", "pnpm", "yarn", "corepack",
                     "cargo install", "gem install", "go install", "curl", "wget",
                     "ssh", "scp", "git push", "git fetch", "git pull"):
            for rule in (f"Bash({tool})", f"Bash({tool} *)"):
                self.assertIn(rule, denied)
        self.assertIn("WebFetch", denied)
        self.assertIn("WebSearch", denied)
        for rule in ("Bash", "Bash(*)"):
            self.assertNotIn(rule, settings["permissions"]["allow"])


@unittest.skipUnless(LINUX_USER, "session shell tests require an unprivileged Linux user")
class SessionTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="wave-session-", dir="/var/tmp")
        self.addCleanup(scratch.cleanup)
        self.base = Path(scratch.name)
        self.repo = self.base / "project"
        self.worktrees = self.base / "project.worktrees"
        self.tools = self.base / "tools"
        self.plugin = self.base / "plugin"
        for directory in (self.repo, self.worktrees, self.tools, self.plugin):
            directory.mkdir()
        self.git("init", "-b", "main")
        self.git("-c", "user.name=Fixture", "-c", "user.email=test@example.test",
                 "commit", "--allow-empty", "-m", "initial")
        self.write(self.tools / "claude", CLAUDE)
        self.write(self.repo / "check",
                   'test -z "${ANTHROPIC_API_KEY:-}${CLAUDE_CODE_OAUTH_TOKEN:-}"\n')
        self.system_path = "/usr/local/bin:/usr/bin:/bin"

    def write(self, path, contents):
        path.write_text(contents, encoding="utf-8")
        path.chmod(0o755)

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.repo), *args], capture_output=True,
            text=True, check=True,
        ).stdout.strip()

    def shell(self, command, path=None):
        return subprocess.run(
            ["/bin/bash", "-c", BOOTSTRAP + command, "session-test",
             str(self.plugin), str(NIGHT), str(self.repo),
             f"{self.tools}:{path or self.system_path}"],
            env={"PATH": ""}, text=True, capture_output=True, timeout=90,
        )

    def doubles(self):
        self.write(self.tools / "bwrap", BWRAP)
        for tool in ("node", "socat"):
            self.write(self.tools / tool, "#!/bin/sh\nprintf 'tool version\\n'\n")
        # Ubuntu does not always install the unversioned executable.
        self.write(self.tools / "python", "#!/bin/sh\nexec python3 \"$@\"\n")

    def test_argv_policy_and_distinct_processes(self):
        self.doubles()
        result = self.shell(
            'probe_session && invoke sonnet "literal prompt" 2 250000'
            ' && invoke opus "denial" 2 -'
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "ok\t1\nerror\t1\n")
        self.assertEqual((self.repo / "probes").read_text().splitlines(),
                         ["--version", "--help", "--version"])
        first, second = map(json.loads, (self.repo / "calls").read_text().splitlines())
        self.assertNotEqual(first[0], second[0])
        argv = first[1]
        self.assertEqual(argv[:6], ["-p", "literal prompt", "--model", "sonnet",
                                    "--output-format", "json"])
        for option, value in (("--plugin-dir", str(self.plugin)), ("--setting-sources", "user"),
                              ("--permission-mode", "dontAsk"), ("--max-budget-usd", "0.250000")):
            self.assertEqual(argv[argv.index(option) + 1], value)
        self.assertIn("--strict-mcp-config", argv)
        self.assertEqual(argv[-3:], ["--add-dir", str(self.worktrees), str(self.plugin)])
        self.assertNotIn("--max-budget-usd", second[1])
        self.assertNotIn("fake-key", argv)
        settings = json.loads(argv[argv.index("--settings") + 1])
        self.assertIn("Bash(bash check)", settings["permissions"]["allow"])
        self.assertNotIn("Bash(bash *)", settings["permissions"]["allow"])
        self.assertEqual(settings["sandbox"]["filesystem"]["allowWrite"],
                         [str(self.repo), str(self.worktrees)])
        mounts = (self.repo / "mounts").read_text().splitlines()
        self.assertIn("--unshare-net", mounts[0])
        self.assertNotIn("--unshare-net", mounts[-1])
        self.assertNotIn("fake-key", "\n".join(mounts))

    def test_auth_limit_and_timeout(self):
        self.doubles()
        result = self.shell("invoke sonnet auth 2 - && invoke sonnet limit 2 -"
                            " && CALL_SECONDS=1 invoke sonnet timeout 10 -")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "auth\t-\nlimit\t-\ntimeout\t-\n")

    def test_refuses_broken_check(self):
        self.doubles()
        self.write(self.repo / "check", "exit 9\n")
        result = self.shell("probe_session && invoke sonnet paid 1 -")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("offline CHECK failed", result.stderr)
        self.assertFalse((self.repo / "calls").exists())

    def test_refuses_missing_node(self):
        self.doubles()
        (self.tools / "node").unlink()
        # Put the version and mount tools in PATH while intentionally excluding node.
        for tool in ("timeout", "git", "python3", "bash", "mkdir", "mktemp",
                     "mkfifo", "rm", "head"):
            (self.tools / tool).symlink_to(shutil.which(tool))
        result = self.shell("probe_session && invoke sonnet paid 1 -", path=str(self.tools))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("missing required executable: node", result.stderr)
        self.assertFalse((self.repo / "calls").exists())

    def test_refuses_failed_isolation(self):
        self.doubles()
        (self.tools / "refuse").touch()
        result = self.shell("probe_session && invoke sonnet paid 1 -")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("isolation unavailable", result.stderr)
        self.assertFalse((self.repo / "calls").exists())

    def require_isolation(self):
        if not shutil.which("bwrap"):
            self.skipTest("bubblewrap is missing")
        test = subprocess.run(["bwrap", "--unshare-user", "--unshare-net",
                               "--ro-bind", "/", "/", "--", "/bin/true"],
                              capture_output=True, text=True)
        if test.returncode:
            self.skipTest("user or network namespace unavailable: " + test.stderr.strip())

    def test_real_linux_probe(self):
        self.require_isolation()
        if not shutil.which("socat", path=self.system_path):
            self.skipTest("socat is missing")
        # Only the Claude CLI and its runtime are doubles: mounts and probed tools are real.
        self.write(self.tools / "node", "#!/bin/sh\nprintf 'tool version\\n'\n")
        self.write(self.tools / "python", "#!/bin/sh\nexec python3 \"$@\"\n")
        result = self.shell("probe_session")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_real_linux_containment(self):
        self.require_isolation()
        sentinel = self.base / "outside"
        sentinel.write_text("before", encoding="utf-8")
        (self.repo / "escape").symlink_to(sentinel)
        previous = self.git("rev-parse", "main")
        self.git("pack-refs", "--all")
        worktree = self.worktrees / "feature"
        self.git("worktree", "add", "-b", "feat/probe", str(worktree))
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen()
            port = listener.getsockname()[1]
            self.write(self.repo / "check", f"""
set -eu
reject() {{
    if (printf changed >"$1"); then exit 1; fi
}}
reject escape
reject {shlex.quote(str(sentinel))}
reject {shlex.quote(str(self.plugin / 'write'))}
reject .git/config
reject .git/HEAD
reject .git/packed-refs
reject .git/refs/heads/main
git branch plan/probe
git -C {shlex.quote(str(worktree))} commit --allow-empty -m isolated
python3 -c 'import socket; socket.create_connection(("127.0.0.1", {port}), 1)' &&
    exit 1
exit 0
""")
            result = self.shell('run_check')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sentinel.read_text(encoding="utf-8"), "before")
        self.assertEqual(self.git("rev-parse", "main"), previous)
        self.assertEqual(self.git("rev-parse", "plan/probe"), previous)
        self.assertNotEqual(self.git("rev-parse", "feat/probe"), previous)


if __name__ == "__main__":
    unittest.main()
