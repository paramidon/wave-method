# Lite solutions (low problems)

## P2. README "Limitations" contradicts itself about the end of a wave in Codex
User problem: the `wave-auto` bullet says the end of a wave in Codex is not verified, then that Codex ran a wave up to
the merge; the first holds only for the run with the permission profile · feature F2

**Edit:** `README.md`, "Limitations": replace the whole bullet that starts `- **wave-auto** was rehearsed` (lines
482-488 at cadeb6b) with

```
- **wave-auto** was rehearsed in the Claude Code CLI and desktop app and in the Codex CLI
  ([rehearsals](docs/rehearsals/)). In Codex with the permission profile, triage, the questions, the plan and the
  launch of a wave's tasks passed, but that run did not reach the end of a wave. With Codex's default permissions
  (escalated git writes) a one-task wave of a hand-written plan ran to its end (the task commit, auto-approval, the
  merge into the integration branch), and with approval policy `never` the run stopped with the permission block
  ([record](docs/rehearsals/codex-escalated-writes.md)). So the end of a wave with the permission profile is not
  verified yet. The Codex desktop app is not rehearsed. The rails of `wave-auto` (`until`, `steps`) are rules of the
  skill, not enforced limits.
```

Sources of the facts: `docs/rehearsals/coordinator-codex-cli.md`, "Not verified" (profile run: the end of the wave was
cut by a usage limit); `docs/rehearsals/codex-escalated-writes.md`, "Runs" and "Not verified" (default permissions).

**Check:** `git grep -n "end of a wave" README.md` prints two lines, both about the run with the permission profile;
`git grep -n -e "up to the merge" -e "Its rails" README.md` prints nothing; the other bullets of "Limitations" are
unchanged (`git diff main -- README.md` shows only this bullet); `git diff --check main` → no output.
