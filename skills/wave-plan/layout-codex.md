# Codex: git writes and permissions

Part of the shared reference of the wave skills (`wave-plan/layout.md`, "Files of this reference").

**Git writes in Codex.** The wave skills write `.git` (branches, refs and claims, commits, merges, worktrees) and files
in `../<repo-folder>.worktrees/`. Codex's default `workspace-write` sandbox refuses both, and Codex can still run such
a command once it is approved, by its automatic reviewer (`approvals_reviewer: auto_review`) or by the user. A session
has one of three kinds of git writes, judged from what its environment states, never from a probe write:

| Git writes | When | What a skill does |
|---|---|---|
| `direct` | full access, or the writable folders include the folder that holds the repository (the `wave` profile) | writes as usual |
| `escalated` | any other sandbox whose approval policy is not `never`, also when the session cannot tell | goes on; a write the sandbox refuses is run again with escalated permissions |
| `none` | the approval policy is `never` and the writable folders do not include the folder that holds the repository (a `read-only` sandbox included) | stops `git-read-only` before it writes anything |

- Never stop only because `.git` is read-only or a folder is outside the writable roots: try the write.
- A write is **refused by the sandbox** when it fails with `Permission denied`, `Access is denied`, `Read-only file
  system`, a lock file that cannot be created or `detected dubious ownership` in a worktree of the repository, or when
  a file edit outside the writable folders is not applied. Run the same command again with escalated permissions
  (`sandbox_permissions: "require_escalated"`, with a one-line justification naming the plan and what is written). This
  holds for every write, the check command run in a worktree included: a check the sandbox refused is not a red check.
- A refused command may have done part of its work (a branch made, a folder left empty): look, then run only what is
  missing.
- After the first refusal, later writes to the same places may ask for escalation at once.
- A claim command the sandbox refused is not a refused claim ("Target claim", "Coordinator claim"): escalate it. Only
  an existing ref refuses a claim.
- An escalation request is not a question to the user: a subagent told to ask nothing still makes it. Where the user is
  the approver, the run waits for them.
- Stop `git-read-only` only when the escalated command is refused too (rejected by the reviewer or the user, or by the
  system again), or the session cannot escalate. Never work around a refusal: no other path, no copy of the repository,
  no `safe.directory` or Codex config change.
- A Codex subagent that may write gets this line in its prompt (`wave-auto`'s step prompt, `wave-run`'s launch header,
  `wave-triage`'s cluster prompt):
  `Git writes: when the sandbox refuses a write (.git, a ref, a file or a check in a worktree), run the same command again with escalated permissions; asking for them is not a question to the user. If that is refused too, or this session cannot ask for them, stop with "Stop git-read-only: <the refused path> — next: <the command to run again>". Never work around a refusal.`

**Permissions in Codex.** With this permission profile Codex writes `.git` and the worktrees without asking; it is also
the only way to run the wave skills when the approval policy is `never`. Put it in `<repository>/.codex/config.toml` of
a trusted project ("Trust" below) or in `~/.codex/config.toml`. Paths are absolute (`~/…` allowed) and written as TOML
literal strings, in single quotes, so that Windows backslashes stay as they are; `<parent>` is the folder that holds
the repository:

```toml
default_permissions = "wave"

[permissions.wave]
filesystem = { ":root" = "read", '<parent>' = "write", ":tmpdir" = "write", '<repository>/.codex' = "read" }
```

**Trust.** Codex applies a project's `.codex/config.toml` only when `~/.codex/config.toml` trusts the project: an
entry under the absolute path of the repository root, in single quotes (Windows paths with backslashes, any letter
case):

```toml
[projects.'<repository>']
trust_level = "trusted"
```

In a project without it Codex runs the thread with its built-in `:read-only` profile: every write then needs approval
("Git writes in Codex"), and with approval policy `never` the skills stop `git-read-only`. For one `codex exec` run,
`-c "projects={'<repository>'={trust_level=\"trusted\"}}"` (bash quoting) trusts it without changing the file. A
profile given on the command line (`-c 'default_permissions="wave"'` with `-c 'permissions.wave.filesystem={…}'`)
applies without trust; Codex then adds the entry itself, as it does when a run in a new folder gets write access.

The sandbox stays on: the agent reads everything, writes only below `<parent>` and in the temp folder, and cannot
change its own profile. Subagents inherit it. On Windows the worktrees it creates belong to the sandbox account, and
git outside the sandbox refuses them (`detected dubious ownership`): the user reviews a feature branch from the main
checkout or names the worktree in `safe.directory`. Keep the file out of git (`.git/info/exclude`): its paths belong
to one machine. On Windows the sandbox keeps denying `.git` to a folder that was a writable folder of an earlier
`workspace-write` session holding that repository, the temp folder included: keep the repository out of the temp
folder and do not use such a folder as `<parent>`. Where the profile cannot be used, full access works (`codex -s
danger-full-access`).

**Stop `git-read-only`.** Its line is `Stop git-read-only: <the refused path> — next: <action>, then <command>`:
`<the refused path>` is `<repository>/.git` when the skill stops before any write, `<command>` is the same command, in
both forms. Outside Codex `<action>` is `allow git and file writes in the repository and in
../<repo-folder>.worktrees/`. In Codex it is `add the permissions below and open a new Codex chat`, and the permission
block follows the stop line. A skill that returns only a line (a coordinated run, a subagent) returns the stop line;
the coordinator prints the block.

The **permission block** is the text below with every `<…>` filled in with this machine's paths: `<repository>` is the
main checkout (the first `worktree` of `git worktree list --porcelain`), `<parent>` the folder that holds it, `<home>`
the Codex home (`CODEX_HOME`, else `.codex` in the user's home folder). On Windows every separator is a backslash. A
path that holds a `'` is written in double quotes with each `\` doubled.
The block is printed as written, in English, whatever the user's language: only each `<…>` is replaced, and no line
is translated, reworded, shortened or added. `wave-auto` holds the same block, kept identical, and a filled example
(its "Stop `git-read-only`"). No skill writes these files.

````
Permissions for Codex. This chat keeps its old ones: a change applies only to a new chat.

1. `<repository>/.codex/config.toml` — create it, or add to it, with `default_permissions` above its first `[…]` line:

```toml
default_permissions = "wave"

[permissions.wave]
filesystem = { ":root" = "read", '<parent>' = "write", ":tmpdir" = "write", '<repository>/.codex' = "read" }
```

2. `<home>/config.toml` — add this, unless it already has this entry (a second one breaks the file):

```toml
[projects.'<repository>']
trust_level = "trusted"
```

3. Add `.codex/` to `<repository>/.git/info/exclude`, then open a new Codex chat in this project and run `<command>`.
````
