# Runs under a coordinator

Part of the shared reference of the wave skills (`wave-plan/layout.md`, "Files of this reference").

## Coordinated runs

`wave-auto` runs the whole pipeline from one session: it delegates every step to a subagent that runs one skill and
returns one line (`wave-auto/SKILL.md`). It reads no plan file; git and `plans/` are its only memory, so the same
command in a new session continues where the last one stopped. This section is the contract between the coordinator
and the skills it starts.

- A **coordinated run** is a skill run whose prompt contains the line
  `Coordinated run · step <step> · unit <unit> · return: wave-plan/layout.md, "Coordinated runs"`.
  It is in autonomous flow ("Flow"), asks the user nothing, starts no subagent and ends with only its return line
  (table below), instead of the report the skill gives the user. Everything else it records where the skill always
  records it: in files under `plans/` and in git.
- The prompt of a `medium` or `high` step starts with the gate line of "Tier gate", and the subagent applies the gate
  before anything else.
- A role that launches subagents stays with the coordinator: the cluster subagents of `wave-triage` step 4 and the task
  subagents of `wave-run`. In a coordinated run such a skill ends where it would launch them and returns what the
  coordinator must launch (`wave-triage`, "Coordinated phases"; `wave-run/task-mode.md`). This holds whether or not a
  subagent could start subagents of its own, which depends on the environment and its version: the pipeline never relies
  on it.
- A return line has no Markdown and nothing before it. Any step may return a stop instead, as its first line:
  `Stop <code>: <one line> — next: <command or action>`. The coordinator reads nothing after the return line.

### Steps

| Step | Skill and arguments | Tier | Return line |
|---|---|---|---|
| `navigate` | `wave-auto/navigator.md` with `start <start> · skip <units, or none>` | low | 0 or more lines `halt <unit>: <reason> — next: <command or action>` (one per halted unit, no limit), then one line `next: <action>` or `done` |
| `triage-ask` | `wave-triage flow autonomous ask <list>` | high | `questions <n> · index <index path>` |
| `triage-answers` | `wave-triage flow autonomous answers <index path>`, with an `Answers:` block | high | `answers recorded · clusters <cluster names, or none>` |
| `triage-cluster` | `wave-triage cluster <cluster> <index path>` | medium | `cluster <cluster>: <n> records · high <h> · unsure <u>` |
| `triage-finish` | `wave-triage flow autonomous finish <index path>` | high | `parts <k> · index <index path> · merged <short hash>` |
| `plan` | `wave-plan flow autonomous <index path> part <K>` | high | `planned <plan folder> · waves <w> · tasks low <l>, medium <m>, high <h>` |
| `re-plan` | `wave-plan <plan folder>` | high | `re-planned <plan folder> · new waves <numbers> · escalated <F-IDs, or none> · held <F-IDs, or none>` |
| `flow` | `wave-run <plan folder> flow autonomous` | medium | `flow autonomous · <plan folder>` |
| `wave` | `wave-run <plan folder> <N>`, also its resume | medium | `waiting <ID>:<tier>[ needs <Needs>]; …` while tasks wait for task mode; else `wave <N> <status> · merged <F-IDs, or none> · review <F-IDs, or none> · blocked <F-IDs, or none>` |
| `task` | `wave-run <plan folder> <N> task <ID>` | the task's complexity | `task <ID>: committed <short hash>`, `task <ID>: already committed <short hash>` or `task <ID>: no commit — <reason>` |
| `status` | `wave-status`, with the plan folder when the start is a plan folder | low | its full report; the only step whose return is not one line |

`<unit>` is a plan folder, or for an index part not planned yet the folder its plan will have
(`plans/<date>-<topic>/plan-<K>`); before the index has parts it is the index path.

### Coordinator claim

Two coordinators of one start would launch the same tasks into the same worktrees. A coordinator therefore holds the ref
`refs/wave-method/claims/auto/<name>` for its whole run, where `<name>` is the index topic, or the plan slug when it
starts from a plan folder. Holder line, in ASCII only: `wave-auto <start> <YYYY-MM-DD HH:MM> run <token>`. Take, refusal
and release work as in "Target claim". A refused claim is the one point of a run where the coordinator offers a
takeover: at the start it asks the user once whether the holder is gone; yes → it moves the ref from the held oid to its
own (`git update-ref <ref> <new oid> <held oid>`); no → stop `wave-running`, naming the holder. It releases the claim
after its last step that can write and before the final `status` step, so that the status report does not list the run's
own claim; a stop that ends the run releases it before the report. A coordinator claim and a target claim are
independent: each step takes the target claim its skill takes.
