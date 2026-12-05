"""A scripted, local substitute for the Claude CLI used by night tests."""

import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True, capture_output=True, text=True,
    ).stdout


def apply_files(checkout, files):
    for relative, contents in files.items():
        path = checkout / relative
        if not path.resolve().is_relative_to(checkout.resolve()) or ".git" in Path(relative).parts:
            raise ValueError(f"unsafe fixture path: {relative}")
        if contents is None:
            path.unlink()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(contents, encoding="utf-8")
    git(checkout, "add", "-A", "--", *files)
    git(checkout, "commit", "-m", "Apply scripted changes")


def commit(repo, branch, files):
    ref = branch if branch.startswith("refs/heads/") else f"refs/heads/{branch}"
    records = git(repo, "worktree", "list", "--porcelain", "-z").split("\0\0")
    for record in records:
        fields = record.split("\0")
        if f"branch {ref}" in fields:
            apply_files(Path(fields[0].removeprefix("worktree ")), files)
            return

    with tempfile.TemporaryDirectory(dir=repo.with_name(repo.name + ".worktrees")) as directory:
        checkout = Path(directory) / "checkout"
        name = ref.removeprefix("refs/heads/")
        git(repo, "worktree", "add", str(checkout), name)
        try:
            apply_files(checkout, files)
        finally:
            git(repo, "worktree", "remove", "--force", str(checkout))


def next_step(scenario, calls, argv):
    with scenario.with_suffix(".state").open("a+", encoding="utf-8") as counter:
        fcntl.flock(counter, fcntl.LOCK_EX)
        with calls.open("a", encoding="utf-8") as log:
            log.write(json.dumps({"argv": argv, "cwd": os.getcwd()}) + "\n")
        counter.seek(0)
        used = int(counter.read() or "0")
        steps = json.loads(scenario.read_text(encoding="utf-8"))
        if used >= len(steps):
            raise ValueError("no scenario step left")
        counter.seek(0)
        counter.truncate()
        counter.write(str(used + 1))
    return steps[used]


def main(argv):
    if "-p" not in argv:
        if "--version" in argv or "-v" in argv:
            print("0.0.0 (fake claude)")
        elif "--help" in argv or "-h" in argv:
            print("fake claude: -p PROMPT --output-format json")
        return 0

    scenario = Path(os.environ["FAKE_CLAUDE_SCENARIO"])
    calls = Path(os.environ["FAKE_CLAUDE_CALLS"])
    try:
        step = next_step(scenario, calls, argv)
        index = argv.index("-p") + 1
        prompt = argv[index] if index < len(argv) else None
        expected = step["expect"]
        if prompt is None or (prompt != expected and re.fullmatch(expected, prompt) is None):
            raise ValueError(f"expected full prompt {expected!r}, got {prompt!r}")
        time.sleep(step.get("sleep", 0))
        repo = Path(os.environ["FAKE_CLAUDE_REPO"])
        for ref, files in step.get("writes", {}).items():
            commit(repo, ref, files)
    except (ValueError, OSError, subprocess.CalledProcessError, re.error) as error:
        print(f"fake claude: {error}", file=sys.stderr)
        return 2

    subtype = step.get("subtype", "success")
    denials = step.get("denials", [])
    output = {
        "type": "result",
        "subtype": subtype,
        "is_error": subtype.startswith("error"),
        "permission_denials": [{}] * denials if isinstance(denials, int) else denials,
        "result": step.get("result", ""),
    }
    if step.get("cost", 0.0) is not None:
        output["total_cost_usd"] = step.get("cost", 0.0)
    print(json.dumps(output))
    return step.get("exit", 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
