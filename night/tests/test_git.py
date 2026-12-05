"""Integration checks for the night driver's Git operations."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
TODO = "plans/2026-11-02-todo-cli"
SHOP = "plans/2026-11-03-shop-fixes"


@unittest.skipIf(os.name == "nt", "requires Linux Bash and GNU timeout")
class NightGitTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="night git ")
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name)
        self.origin = self.base / "origin.git"
        self.peer = self.base / "peer"
        self.repo = self.base / "clone"
        self.worktrees = self.base / "clone.worktrees"
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                        GIT_AUTHOR_NAME="Night Test", GIT_AUTHOR_EMAIL="night@example.test",
                        GIT_COMMITTER_NAME="Night Test", GIT_COMMITTER_EMAIL="night@example.test")
        self.git(self.base, "init", "--bare", "-b", "main", self.origin)
        self.git(self.base, "clone", self.origin, self.peer)
        for example, plan in (("01-greenfield-todo-cli", TODO), ("02-bugfix-batch", SHOP)):
            shutil.copytree(ROOT / "examples" / example, self.peer / plan)
        (self.peer / "Yarn.LOCK").write_text("seed\n", encoding="utf-8")
        self.git(self.peer, "add", ".")
        self.git(self.peer, "commit", "-m", "Add plans and lockfile")
        self.git(self.peer, "push", "origin", "main")
        self.git(self.base, "clone", self.origin, self.repo)

    def git(self, folder, *args):
        return subprocess.run(
            ["git", "-C", folder, *args], env=self.env, check=True,
            capture_output=True, text=True,
        ).stdout.strip()

    def commit(self, folder, path, content):
        (folder / path).write_text(content, encoding="utf-8")
        self.git(folder, "add", "--", path)
        self.git(folder, "commit", "-m", f"Update {path}")
        return self.git(folder, "rev-parse", "HEAD")

    def shell(self, script, **extra):
        result = subprocess.run(
            ["bash", "-euo", "pipefail", "-c", 'source "$NIGHT_GIT"\n' + script],
            env=dict(self.env, NIGHT_GIT=str(ROOT / "night" / "git.sh"),
                     CHECKER=str(ROOT / "skills/wave-plan/scripts/status_check.py"),
                     REPO=str(self.repo), WT=str(self.worktrees), PEER=str(self.peer),
                     ORIGIN=str(self.origin), TODO=TODO, SHOP=SHOP, **extra),
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def test_sync_restart_dirty_and_diverged_plan_with_concurrent_push(self):
        local_plan = self.worktrees / "todo-cli-plan"
        shop_plan = self.worktrees / "shop-fixes-plan"
        self.git(self.repo, "worktree", "add", "-b", "plan/todo-cli", local_plan, "main")
        self.git(self.repo, "worktree", "add", "-b", "plan/shop-fixes", shop_plan, "main")
        self.commit(shop_plan, f"{SHOP}/local.txt", "local tracking\n")

        self.git(self.peer, "switch", "-c", "plan/shop-fixes")
        remote_shop = self.commit(self.peer, f"{SHOP}/remote.txt", "remote tracking\n")
        self.git(self.peer, "push", "origin", "plan/shop-fixes")
        self.git(self.peer, "switch", "-c", "plan/todo-cli", "main")
        remote_plan = self.commit(self.peer, f"{TODO}/remote.txt", "remote tracking\n")
        self.git(self.peer, "push", "origin", "plan/todo-cli")
        self.git(self.peer, "switch", "main")
        pinned = self.commit(self.peer, "new-main.txt", "main advanced\n")
        self.git(self.peer, "push", "origin", "main")
        self.git(self.peer, "switch", "-c", "feat/todo-cli/F1-todo-store-and-cli")
        remote_feature = self.commit(self.peer, "remote-feature.txt", "remote only\n")
        self.git(self.peer, "push", "origin", "HEAD")

        self.shell(r"""
            GUARD_EXTRA=()
            sync_main
            [[ $MAIN_OID == "$PINNED" ]]
            printf 'dirty\n' > "$WT/todo-cli-plan/untracked"
            if sync_plan "$TODO"; then exit 40; fi
            [[ $(git -C "$WT/todo-cli-plan" rev-parse HEAD) != "$REMOTE_PLAN" ]]
            rm -- "$WT/todo-cli-plan/untracked"
            if sync_plan "$SHOP"; then exit 41; fi
            if publish shop-fixes; then exit 42; fi
            sync_plan "$TODO"
            [[ $SLUG == todo-cli && $TRACK == "$WT/todo-cli-plan" && $PLAN_DIR == "$TRACK/$TODO" ]]
            [[ $(git -C "$TRACK" rev-parse HEAD) == "$REMOTE_PLAN" ]]
            f1=refs/heads/feat/todo-cli/F1-todo-store-and-cli
            [[ $(feature_heads todo-cli) == "$(printf 'F1\t%s\t%s' "$f1" "$REMOTE_FEATURE")" ]]
            git -C "$REPO" worktree add "$WT/todo-cli-F1" "$f1" >/dev/null
            git -C "$WT/todo-cli-F1" switch feat/todo-cli/F1-todo-store-and-cli
            git -C "$WT/todo-cli-F1" commit --allow-empty -m 'Local ahead'
            ahead=$(git -C "$WT/todo-cli-F1" rev-parse HEAD)
            sync_main
            sync_plan "$TODO"
            [[ $(git -C "$WT/todo-cli-F1" rev-parse HEAD) == "$ahead" ]]
            git -C "$TRACK" commit --allow-empty -m 'Advance tracking'
            git -C "$PEER" commit --allow-empty -m 'Concurrent advancement'
            git -C "$PEER" push origin HEAD
            concurrent=$(git -C "$PEER" rev-parse HEAD)
            f2=refs/heads/feat/todo-cli/F2-usage-readme
            git -C "$REPO" update-ref "$f2" "$MAIN_OID"
            git -C "$REPO" branch task/todo-cli/F1-w1-A "$MAIN_OID"
            git -C "$REPO" tag -a local-tag -m 'Local tag'
            if publish todo-cli; then exit 43; fi
            [[ $(git -C "$ORIGIN" rev-parse "$f1") == "$concurrent" ]]
            [[ $(git -C "$ORIGIN" rev-parse "$f2") == "$MAIN_OID" ]]
            [[ $(git -C "$ORIGIN" rev-parse refs/heads/plan/todo-cli) == "$(git -C "$TRACK" rev-parse HEAD)" ]]
            [[ $(git -C "$ORIGIN" rev-parse HEAD) == "$PINNED" ]]
            [[ $(git -C "$REPO" rev-parse HEAD) == "$PINNED" ]]
            [[ -z $(git -C "$ORIGIN" for-each-ref refs/heads/task/ refs/tags/) ]]
        """, PINNED=pinned, REMOTE_PLAN=remote_plan, REMOTE_FEATURE=remote_feature)
        self.assertEqual(self.git(self.origin, "rev-parse", "plan/shop-fixes"), remote_shop)

    def test_guard_finds_renamed_and_reverted_paths_only_on_own_feature(self):
        result = self.shell(r"""
            GUARD_EXTRA=('*/custom.guard')
            sync_main
            sync_plan "$TODO"
            git -C "$REPO" worktree add -b feat/todo-cli/F1-todo-store-and-cli "$WT/todo-cli-F1" "$MAIN_OID"
            feature=$WT/todo-cli-F1
            git -C "$feature" mv Yarn.LOCK plain.txt
            mkdir "$feature/new dir"
            path=$'new dir/sub\tfolder'
            mkdir "$feature/$path"
            printf 'guard\n' > "$feature/$path/custom.guard"
            git -C "$feature" add .
            git -C "$feature" commit -m 'Rename and add'
            offending=$(git -C "$feature" rev-parse HEAD)
            git -C "$feature" revert --no-edit HEAD
            git -C "$REPO" branch feat/todo-cli/F2-usage-readme "$MAIN_OID"
            scanned=$(guard_features todo-cli)
            [[ $scanned == *"$(printf 'F1\t%s\tYarn.LOCK' "$offending")"* ]]
            [[ $scanned == *'sub\tfolder/custom.guard'* && $scanned != *$'F2\t'* ]]
            [[ $(git -C "$ORIGIN" rev-parse HEAD) == "$MAIN_OID" ]]
            [[ $(git -C "$REPO" rev-parse HEAD) == "$MAIN_OID" ]]
        """)
        self.assertNotIn("guard scan failed", result.stderr)

    def test_tracking_edits_outside_plan_and_changed_git_config_stop_publication(self):
        self.shell(r"""
            GUARD_EXTRA=()
            sync_main
            sync_plan "$TODO"
            printf 'outside\n' > "$TRACK/outside"
            git -C "$TRACK" add outside
            git -C "$TRACK" commit -m 'Touch path outside the plan'
            if publish todo-cli; then exit 44; fi
            [[ -z $(git -C "$ORIGIN" for-each-ref refs/heads/plan/) ]]
            sync_plan "$SHOP"
            git -C "$REPO" config push.default matching
            if publish shop-fixes; then exit 45; else [[ $? == 2 ]]; fi
            [[ -z $(git -C "$ORIGIN" for-each-ref refs/heads/plan/) ]]
        """)
