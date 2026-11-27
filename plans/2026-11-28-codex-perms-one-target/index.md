# Codex perms, one target — index

- Index: `plans/2026-11-28-codex-perms-one-target/index.md` · created 2026-11-28 · base: 773837b · triaged 2026-11-28 00:54 – 2026-11-28 01:01; re-scoped P1 2026-11-28 01:09 – 2026-11-28 01:10

## Source

The user's list, verbatim:

> решить проблемы
>
> 1. почему чат ГПТ остановился при старте команды "[$wave-method:wave-auto](C:/Users/user1//.codex/plugins/cache/wave-method/wave-method/2.14.0/skills/wave-auto/SKILL.md) запустить автономную реализацию игры. учесть уже реализованное."
>
> Stop git-read-only. В этой сессии D:\Documents\cozy-butcher\.git доступен только для чтения. wave-auto требует записи в .git для создания веток и коммитов, а также в D:\Documents\cozy-butcher.worktrees для рабочих копий. Запуск остановился до проверки уже реализованных функций.
>
> 2. насчёт целевой ветки - куда сливается вся функциональность? Я хочу чтобы в конечном итоге всё в одну ветку но не в main. Т.е. волны продолжают обладать своими ворктрии и ветками как раньше, но фичи при автомерже должны мержиться в одну целевую ветку. Т.е. я утром прихожу, переключасюсь на эту ветку где реализованы фичи , тестирую, и только потом сам мержу эту жирную ветку с фичами в мейн.

## Findings in the user's other repository

Read-only look at `D:\Documents\cozy-butcher` and its Codex session log, 2026-11-28:

- The run was the Codex desktop app, plugin wave-method 2.14.0. Its sandbox was the default `workspace-write`:
  write `D:\Documents\cozy-butcher` and the temp folders, read-only `.git`, `.agents`, `.codex`. The project is
  trusted in `~/.codex/config.toml`, but neither that file (no `default_permissions`) nor the project (no
  `.codex/config.toml`) has the `wave` permission profile of `wave-plan/layout.md`, "Permissions in Codex".
- `wave-auto` stopped `git-read-only` in its capability check, before any step, **without running a single
  command** (0 tool calls in the session log): it read the sandbox description (`.git` read-only) and stopped.
  Its "Next" said only "open the project in a session with write access to both folders; the `wave` profile is
  described in Permissions in Codex", with a link to `layout.md`: no ready text with this machine's paths, no file
  to put it in, no word that the profile applies only to a new Codex thread.
- The same repository worked on 2026-11-24 with plugin 2.12.0 and the **same** sandbox (`workspace-write`,
  read-only `.git`) and the same approvals (`approval_policy: on-request`, `approvals_reviewer: auto_review`,
  identical in the 2026-11-28 session): a git write failed with `Permission denied`, Codex re-ran the command with
  `sandbox_permissions: "require_escalated"`, and its automatic reviewer approved it (5 such escalations in the
  log `rollout-2026-11-24T16-06-24-…`). That is how its branches, commits and worktrees were made.
- The pre-check that stops before trying came with v2.13.0 (commits `d00e129`, `c17fc6c` of plan
  `desktop-coordinator-p2`). So the stop is a regression of wave-method, not a refusal by Codex.
- The repository already has one integration branch, `integration/burger-truck-prologue` (26 commits not in
  `main`: index `plans/2026-11-24-burger-truck-prologue`, part 1 merged, part 2 planned). The free-text start
  "запустить автономную реализацию игры. учесть уже реализованное." is a list start (`wave-auto/SKILL.md:30`): it
  would have made a new index, a new topic and a second integration branch created from `main`, so the new plans
  would not have seen the code of `integration/burger-truck-prologue`.

## Problems

### P1. wave-auto stops `git-read-only` in Codex before trying, though Codex can get each git write approved
**User's words:** "почему чат ГПТ остановился при старте команды … Stop git-read-only. В этой сессии
D:\Documents\cozy-butcher\.git доступен только для чтения. … Запуск остановился до проверки уже реализованных
функций."; and after the analysis: "снала объясни почему кодекс отказался работать? Он прекрасно работал" — then,
on the proposal to re-scope this problem to the regression: "Да, перепиши".
**Clarifications:** (user's answers, 2026-11-28)
- Do not stop in advance when the session can get a git write approved per command (Codex with an approval policy
  that allows escalation, such as `on-request`, with the user or the automatic reviewer approving): try the write;
  on `Permission denied`, re-run it with escalated permissions as Codex offers; stop `git-read-only` only when the
  write is still refused, or when the session can neither write nor escalate (`approval_policy: never` with
  read-only `.git`).
- The ready-text fix the user chose first stays as the stop's content for that case: the profile and trust lines
  filled in with this machine's paths, the file to put them in, and that a new Codex chat (thread) must be opened
  afterwards. No installer command that writes the config.
**Where:** `skills/wave-auto/SKILL.md:72-73` (capability check: "from the sandbox and writable folders its
environment states … no → stop `git-read-only` before any step") and `:317` (stop table, `next:`) ·
`skills/wave-plan/layout.md:166` (Vendors, row "git writes": only the profile, no escalation), `:194-219`
("Permissions in Codex", the one `git-read-only` stop line every skill uses) · `skills/wave-run/SKILL.md:116` (stop
table: "a git write is refused" — already after trying) · `README.md:62` ("Codex permissions"; the desktop app is
not rehearsed with the profile) · `skills/wave-plan/CHANGELOG.md` (regression since v2.13.0).
**Reuse:** the 2026-11-24 session as the working pattern (`Permission denied` → `require_escalated` → approved);
`wave-run`'s stop condition, which already stops only on a refused write; the profile and trust TOML of
`layout.md:184-201` for the ready text (`<parent>` = the folder holding the repository, `<repository>` from
`git rev-parse --show-toplevel`).
**Likely cause:** the v2.13.0 capability check treats "not writable without approval" as "not writable", and judges
it from the sandbox description instead of a write attempt. Unverified: in `wave-auto` the git writes are made by
step subagents (`spawn_agent`), while on 2026-11-24 the root agent made them; whether a subagent can escalate and
the automatic reviewer approves its request must be checked (rehearsal), and the profile stays the fallback where it
cannot.
**Difficulty:** medium · **Size:** 2–3 tasks (capability check and stop rule in `wave-auto` and `layout.md` with the
escalation path and the ready stop text; a rehearsal of a subagent's escalated git write in Codex; README and
changelog)
**Depends on:** P2 (same files: `skills/wave-auto/SKILL.md`, `skills/wave-plan/layout.md`)

### P2. One extra branch that collects every autonomously merged feature of the repository
**User's words:** "насчёт целевой ветки - куда сливается вся функциональность? Я хочу чтобы в конечном итоге всё в
одну ветку но не в main. Т.е. волны продолжают обладать своими ворктрии и ветками как раньше, но фичи при автомерже
должны мержиться в одну целевую ветку. Т.е. я утром прихожу, переключасюсь на эту ветку где реализованы фичи ,
тестирую, и только потом сам мержу эту жирную ветку с фичами в мейн."; also item 1: "учесть уже реализованное".
**Clarifications:** "существующий флоу веток оставить как есть НО добавлчется ещё одна, назови её all_features
как-нибудь." — the per-index integration branches (`integration/<topic>`) and the feature, task and tracking
branches stay as they are; one more branch is added that ends up holding all autonomously merged work of the
repository. The existing `integration/burger-truck-prologue` of the user's game repository becomes part of it
("Сделать её общей") (user's answers, 2026-11-28).
**Where:** `skills/wave-plan/layout.md:442` ("Flow"), `:480` ("Integration target": created from `<main branch>`,
receives only `merge --no-ff`), `:506` ("Target claim"), `:597` ("Results of an autonomous run"), `:689` ("Chained
parts and the integration branch") · `skills/wave-run/autonomous.md:33-66` ("Integration target", create and
bring in `<main branch>`) and `:107` ("Auto-approval", the merge record) · `skills/wave-run/merge.md` · 
`skills/wave-auto/SKILL.md:20-31` (start forms: free text is a list start), `:44` (hard rule naming the target) ·
`skills/wave-auto/navigator.md:24` (reads every `integration/*` branch) · `skills/wave-status/SKILL.md:48`, `:100`,
`:116` (`Integration:` line, merged-not-in-main view) · `skills/wave-plan/scripts/status_check.py:191-194`
(`flow-target`) · `README.md:221` ("Choosing the flow"), `:236` ("The integration branch").
**Reuse:** the integration worktree and its checks (`target-unsafe`), the target claim ref scheme, `merge --no-ff`
only, the main-readiness rule, the results view; the cozy-butcher state above as the migration case.
**Likely cause:** the integration branch is keyed to one index (`integration/<topic>`) or one raw-list plan; nothing
gathers several of them, and a new list is planned from `<main branch>`, so it cannot see features that sit only in
an integration branch (gap).
**Difficulty:** high — the approach is open: when and by whom the extra branch receives work (after each
auto-approved feature merge, after each wave, or by a separate step), its name under the `integration/*`
conventions, conflicts between per-index branches meeting there, whether new indexes and plans start from it,
its claim and readiness checks, and how `wave-status`, `wave-auto` and the results view show it.
**Size:** 4+ tasks; modules `wave-plan/layout.md`, `wave-run` (autonomous, merge), `wave-plan`, `wave-triage`,
`wave-auto` (+ navigator), `wave-status`, `status_check.py`, README.
**Depends on:** P1 (same files: `skills/wave-auto/SKILL.md`, `skills/wave-plan/layout.md`)

## Parts

| Part | Problems | Points | Plan slug | Plan when | Command |
|---|---|---|---|---|---|
| 1 | P1 | 2 | `codex-perms-one-target-p1` | now | `/wave-plan plans/2026-11-28-codex-perms-one-target/index.md part 1`<br>`$wave-plan plans/2026-11-28-codex-perms-one-target/index.md part 1` |
| 2 | P2 | 5 | `codex-perms-one-target-p2` | after part 1 is merged | `/wave-plan plans/2026-11-28-codex-perms-one-target/index.md part 2`<br>`$wave-plan plans/2026-11-28-codex-perms-one-target/index.md part 2` |

Part status is not written here: a part is planned when its plan folder `plan-<K>/` exists; it is done when every
feature in that plan is `✅ merged`.

## Assumptions
- P2: the extra branch is named `integration/all-features` (kebab-case, like every branch the skills create); the
  user said "all_features как-нибудь", so the exact name is wave-plan's choice within the naming rules.
- P2: "учесть уже реализованное" — new lists (indexes) and their plans in autonomous flow see the code of the extra
  branch, so work merged there but not yet in `main` counts as done; wave-plan decides how (start point of a new
  `integration/<topic>`, or planning against the extra branch).
- P2: the extra branch is only ever merged into `main` by the user, like every integration branch; no skill does.
- P2: taking an existing integration branch into the extra branch (the cozy-butcher case) is part of the design,
  not a manual step for the user.
- P1: the fix changes skill files and README only, plus a rehearsal in Codex; no skill writes Codex config files.
- P1 (re-scoped 2026-11-28 from "ready permission text" to the v2.13.0 regression) is now `medium`, so it can no
  longer share a part with P2 (`high` of size 4+ goes alone, with `low` companions only). They share two files, so
  part 2 is planned after part 1 is merged. P1 goes first, against the usual hard-to-easy order, because it blocks
  every `wave-auto` run in Codex, including the runs that would carry P2.

## Open questions
- none
