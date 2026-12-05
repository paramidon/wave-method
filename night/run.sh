#!/usr/bin/env bash
# Run queued wave plans overnight: bash night/run.sh /absolute/night.conf
# Exit 0: every queued plan is ready for review, or the night window is closed.
# Exit 1: a plan needs attention, the report failed, or a signal interrupted the run.
# Exit 2: configuration, preflight, lock or global safety error.

set -uo pipefail
umask 077
export LC_ALL=C
unset CDPATH BASH_ENV ENV GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY \
    GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_COMMON_DIR GIT_NAMESPACE

# Only builtins until the config supplies PATH: the service may start with none.
source_dir=${BASH_SOURCE[0]}
if [[ $source_dir == */* ]]; then source_dir=${source_dir%/*}; else source_dir=.; fi
ROOT=$(cd -P -- "$source_dir/.." && pwd -P) || exit 2
NIGHT=$ROOT/night
CHECKER=$ROOT/skills/wave-plan/scripts/status_check.py

REPORT_READY=''

note() { printf 'night: %s\n' "$*" >&2; }
die() {
    note "$*"
    [[ -z $REPORT_READY ]] || report_night 2 "the night stopped: $*"
    exit 2
}

if (( $# != 1 )) || [[ $1 != /* ]]; then die 'usage: bash night/run.sh /absolute/night.conf'; fi
CONF=$1
[[ -f $CONF && -r $CONF ]] || die "cannot read config: $CONF"
unset REPO QUEUE STATE_DIR REPORT_DIR PATH CHECK MODEL REPLAN_MODEL START END CALL_SECONDS
MAX_TASKS=3 BUDGET_USD='' REPORT_DIR='' GUARD_EXTRA=()
# shellcheck source=/dev/null
source "$CONF" || die "cannot load config: $CONF"
set +e -uo pipefail

# Helpers declare global arrays, so they are sourced outside any function.
for helper in git session state; do
    # shellcheck source=/dev/null
    source "$NIGHT/$helper.sh" || die "cannot load $NIGHT/$helper.sh"
done

declare -a FOLDERS=() PATH_DIRS=() PARKS=()
declare -A SLUGS=() TRACKS=() MAIN_SLUGS=() UNSAFE=() PUBLISHED=()
GLOBAL='' COMPROMISED='' BROKEN='' INTERRUPTED='' CHILD='' WORK=''
BUDGET_MICRO=- VERDICT='' RESULT='' REASON=''

# The checker tolerates a missing wave file. Reuse its table parser to require them all.
WAVE_FILES='
import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]).parent))
from status_check import read_plan
folder = Path(sys.argv[2]).resolve()
for _, row in read_plan(folder, lambda *violation: None)[1]["Waves"]:
    name = row.get("File", "").strip("`") or "waves/w%02d.md" % int(row["Wave"])
    path = (folder / name).resolve()
    if folder not in path.parents or not path.is_file():
        sys.exit("wave %s file is not in the plan: %s" % (row["Wave"], name))
'

NESTED_MOUNTS='
import re
import sys
with open("/proc/self/mountinfo", encoding="utf-8", errors="surrogateescape") as table:
    for line in table:
        point = re.sub(r"\\([0-7]{3})", lambda match: chr(int(match[1], 8)), line.split()[4])
        if any(point.startswith(root + "/") for root in sys.argv[1:]):
            sys.exit("nested mount: " + point)
'

# Configuration and queue

validate_config() {
    local name fraction hhmm='^([01][0-9]|2[0-3]):[0-5][0-9]$'
    for name in REPO QUEUE STATE_DIR PATH MODEL REPLAN_MODEL START END CALL_SECONDS; do
        [[ -n ${!name-} ]] || die "config must set $name"
    done
    [[ $(declare -p CHECK 2>/dev/null) == 'declare -a'* ]] && (( ${#CHECK[@]} )) ||
        die 'config must set CHECK to a nonempty array'
    [[ $(declare -p GUARD_EXTRA 2>/dev/null) == 'declare -a'* ]] || die 'GUARD_EXTRA must be an array'

    [[ $PATH != :* && $PATH != *: && $PATH != *::* ]] || die "PATH has an empty directory: $PATH"
    IFS=: read -r -a PATH_DIRS <<< "$PATH"
    for name in "${PATH_DIRS[@]}"; do
        [[ $name == /* ]] || die "PATH has a relative directory: $PATH"
    done
    export PATH
    for name in bash git timeout python3 python bwrap socat node claude flock date realpath \
        sha256sum find sort mktemp mkdir mkfifo head rm mv sleep; do
        command -v -- "$name" >/dev/null || die "missing required executable: $name (PATH=$PATH)"
    done

    [[ $CALL_SECONDS =~ ^[1-9][0-9]{0,8}$ ]] || die "CALL_SECONDS must be a positive integer: $CALL_SECONDS"
    [[ $MAX_TASKS =~ ^[1-9][0-9]{0,8}$ ]] || die "MAX_TASKS must be a positive integer: $MAX_TASKS"
    for name in MODEL REPLAN_MODEL; do
        [[ ${!name} =~ ^[^-[:space:]][^[:space:]]*$ ]] || die "$name must be a model name"
    done
    [[ $START =~ $hhmm && $END =~ $hhmm && $START != "$END" ]] ||
        die "START and END must be different HH:MM times: $START, $END"
    if [[ -n $BUDGET_USD ]]; then
        [[ $BUDGET_USD =~ ^([0-9]{1,12})(\.([0-9]{1,6}))?$ ]] ||
            die "BUDGET_USD must be dollars with at most six decimals: $BUDGET_USD"
        fraction=${BASH_REMATCH[3]}000000
        BUDGET_MICRO=$((10#${BASH_REMATCH[1]} * 1000000 + 10#${fraction:0:6}))
        (( BUDGET_MICRO > 0 )) || die 'BUDGET_USD must be positive or empty'
    fi
}

canonical() {
    local resolved
    [[ $1 == /* && $1 != / ]] && resolved=$(realpath -e -- "$1" 2>/dev/null) && [[ $resolved == "$1" ]]
}

overlap() { [[ $1 == "$2" || $1 == "$2"/* || $2 == "$1"/* ]]; }

validate_locations() {
    local name other directory resolved
    local -a locations=(REPO WT ROOT QUEUE CONF STATE_DIR)
    for name in REPO STATE_DIR; do
        [[ -d ${!name} ]] && canonical "${!name}" || die "$name must be a canonical directory: ${!name}"
    done
    for name in QUEUE CONF; do
        [[ -f ${!name} ]] && canonical "${!name}" || die "$name must be a canonical file: ${!name}"
    done
    WT=$REPO.worktrees
    if [[ -e $WT || -L $WT ]]; then
        [[ -d $WT ]] && canonical "$WT" || die "worktree directory must be canonical: $WT"
    fi
    if [[ -n $REPORT_DIR ]]; then
        [[ $REPORT_DIR == /* && $REPORT_DIR != / && $REPORT_DIR != */ ]] ||
            die "REPORT_DIR must be an absolute directory path: $REPORT_DIR"
        if [[ -e $REPORT_DIR || -L $REPORT_DIR ]]; then
            [[ -d $REPORT_DIR ]] && canonical "$REPORT_DIR" ||
                die "REPORT_DIR must be a canonical directory: $REPORT_DIR"
        fi
        locations+=(REPORT_DIR)
    fi
    for name in "${locations[@]}"; do
        for other in "${locations[@]}"; do
            [[ $name == "$other" ]] || ! overlap "${!name}" "${!other}" ||
                die "$name and $other must be separate locations: ${!name}, ${!other}"
        done
    done
    for directory in "${PATH_DIRS[@]}"; do
        resolved=$(realpath -m -- "$directory") || die "cannot resolve PATH directory: $directory"
        for name in "$REPO" "$WT"; do
            [[ $directory != "$name" && $directory != "$name"/* &&
               $resolved != "$name" && $resolved != "$name"/* ]] ||
                die "PATH directory is under a writable tree: $directory"
        done
    done
    [[ -d $REPO/.git && ! -L $REPO/.git ]] || die "REPO must be a standard clone: $REPO"
}

read_queue() {
    local line number=0
    local -A seen=()
    local entry='^plans/[0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z0-9][a-z0-9-]*(/plan-[1-9][0-9]*)?$'
    python3 -I -c 'import sys
data = open(sys.argv[1], "rb").read()
data.decode("utf-8")
sys.exit(b"\0" in data)' "$QUEUE" 2>/dev/null || die "queue must be UTF-8 text: $QUEUE"
    while IFS= read -r line || [[ -n $line ]]; do
        number=$((number + 1))
        line=${line%$'\r'}
        [[ ! $line =~ ^[[:space:]]*(#.*)?$ ]] || continue
        [[ $line =~ $entry ]] || die "invalid queue entry at $QUEUE:$number: $(printf '%q' "$line")"
        [[ ! ${seen[$line]+x} ]] || die "duplicate queue entry at $QUEUE:$number: $line"
        seen[$line]=1
        FOLDERS+=("$line")
    done <"$QUEUE"
}

prepare_trees() {
    local found
    mkdir -p -- "$WT" && canonical "$WT" || die "cannot prepare the worktree directory: $WT"
    python3 -I -c "$NESTED_MOUNTS" "$REPO" "$WT" || die 'writable trees must not contain mounts'
    found=$(find "$REPO" "$WT" -xdev \( -name .netrc -o -name .git-credentials \
        -o -name .credentials.json \) -print -quit) || die 'cannot scan the writable trees'
    [[ -z $found ]] || die "credential file in a writable tree: $found"
}

# Stopping, journal and processes

global_stop() {
    note "global stop: $1"
    GLOBAL=${GLOBAL:-$1}
}

persist() {
    record "$@" 9<&- && return 0
    BROKEN=1
    global_stop "cannot persist the night state: $STATE"
    return 1
}

halt_night() {
    [[ -z $HALT ]] || return 0
    note "no more calls: $1"
    persist halt - - - "$1" || HALT=$1
}

compromised() {
    COMPROMISED=1
    global_stop "$1"
    persist halt - - - "compromise: $1"
}

may_continue() { [[ -z $COMPROMISED$BROKEN$INTERRUPTED ]]; }

process_tree() {
    local stat line pid parent index=0
    local -A children=()
    local -a tree=("$1")
    for stat in /proc/[0-9]*/stat; do
        { IFS= read -r line <"$stat"; } 2>/dev/null || continue
        pid=${line%% *}
        read -r _ parent _ <<< "${line##*) }"
        children[$parent]+=" $pid"
    done
    while (( index < ${#tree[@]} )); do
        pid=${tree[index]}
        # shellcheck disable=SC2206
        tree+=(${children[$pid]-})
        index=$((index + 1))
    done
    printf '%s\n' "${tree[@]}"
}

running() {
    local line
    { IFS= read -r line <"/proc/$1/stat"; } 2>/dev/null || return 1
    [[ ${line##*) } != [ZX]* ]]
}

# GNU timeout leaves its parent's process group, so signal every descendant.
terminate_tree() {
    local pid tries alive
    local -a tree
    mapfile -t tree < <(process_tree "$1")
    kill -TERM "${tree[@]}" 2>/dev/null
    for (( tries = 0; tries < 100; tries++ )); do
        alive=0
        for pid in "${tree[@]}"; do
            if running "$pid"; then alive=1; fi
        done
        (( alive )) || return 0
        sleep 0.1
    done
    kill -KILL "${tree[@]}" 2>/dev/null
}

interrupt() {
    [[ -z $INTERRUPTED ]] || return 0
    INTERRUPTED=$1
    note "received $1: no more calls; recovery evidence is kept"
    [[ -z $CHILD ]] || terminate_tree "$CHILD"
}

# Run a function without the lock descriptor, so that a signal can stop it.
run_child() {
    local output=$1 status
    shift
    ( exec 9<&-; "$@" ) >"$output" &
    CHILD=$!
    [[ -z $INTERRUPTED ]] || terminate_tree "$CHILD"
    wait "$CHILD"
    status=$?
    while kill -0 "$CHILD" 2>/dev/null; do
        wait "$CHILD"
        status=$?
    done
    CHILD=''
    return "$status"
}

# Plan state

checker() { timeout -k 5s 60s python3 -I "$CHECKER" "$@" 9<&-; }

tracking_tip() { night_ref "refs/heads/plan/${SLUGS[$1]}"; }

known_tip() {
    night_ref "refs/heads/plan/${SLUGS[$1]-${MAIN_SLUGS[$1]-}}" 2>/dev/null || printf '%s\n' -
}

parked_ids() {
    local key
    PARKS=()
    for key in "${!PARKED[@]}"; do
        [[ $key != "$1,"* ]] || PARKS+=("${key#"$1,"}")
    done
}

park_feature() {
    local tip
    [[ ! ${PARKED[$1,$2]+x} ]] || return 0
    tip=$(known_tip "$1")
    note "parking $2 of $1: $3"
    persist park "$1" "$2" "$tip" "$3"
}

stop_plan() {
    local tip
    tip=$(known_tip "$1")
    note "stopping $1: $3"
    persist stop "$1" "$2" "$tip" "$3"
}

skip_plan() {
    local tip
    tip=$(known_tip "$1")
    note "skipping $1: $HALT"
    persist skip "$1" "$2" "$tip" "$HALT"
}

# Mark the result of the current call as unfit for publication.
unsafe() {
    UNSAFE[$1]=1
    VERDICT="$2 [no-push]"
}

read_outcome() {
    local -a args=("${TRACKS[$1]}/$1" --outcome)
    parked_ids "$1"
    (( ${#PARKS[@]} == 0 )) || args+=(--park "${PARKS[@]}")
    checker "${args[@]}" >"$2.part" && mv -- "$2.part" "$2"
}

check_plan() {
    local directory=${TRACKS[$1]}/$1 report
    if ! report=$(checker "$directory" 2>&1); then
        REASON="plan-check-failed: ${report//$'\n'/; }"
        return 1
    fi
    if ! report=$(timeout -k 5s 60s python3 -I -B -c "$WAVE_FILES" "$CHECKER" "$directory" 2>&1 9<&-); then
        REASON="wave-file-missing: ${report//$'\n'/; }"
        return 1
    fi
}

outcome_ids() {
    local kind id list=''
    while IFS=$'\t' read -r kind id _; do
        [[ $kind != "$2" ]] || list+=${list:+,}$id
    done <"$1"
    printf '%s\n' "${list:--}"
}

wave_state() {
    local kind id state detail
    WAVE_STATUS=- WAVE_STOP=- ACTIVE=''
    while IFS=$'\t' read -r kind id state detail; do
        [[ $kind == wave ]] || continue
        [[ $state != active ]] || ACTIVE=$id
        if [[ $id == "$2" ]]; then WAVE_STATUS=$state WAVE_STOP=$detail; fi
    done <"$1"
}

heads_of() {
    local heads id ref oid list=''
    heads=$(feature_heads "$1") || return 1
    while IFS=$'\t' read -r id ref oid; do
        [[ -z $id ]] || list+=${list:+,}$ref@$oid
    done <<< "$heads"
    printf '%s\n' "${list:--}"
}

plan_ref_line() {
    [[ $2 == "refs/heads/plan/$1 "* || $2 == "refs/heads/feat/$1/"* || $2 == "refs/heads/task/$1/"* ]]
}

foreign_refs() {
    local refs line
    refs=$(night_git -C "$REPO" for-each-ref --format='%(refname) %(objectname)' refs/heads/) || return 1
    while IFS= read -r line; do
        plan_ref_line "$1" "$line" || printf '%s\n' "$line"
    done <<< "$refs"
}

plan_refs() {
    local line
    while IFS= read -r line; do
        ! plan_ref_line "$1" "$line" || printf '%s\n' "$line"
    done <<< "$2"
}

quarantine_changed_plans() {
    local current=$1 folder slug
    for folder in "${FOLDERS[@]}"; do
        slug=${MAIN_SLUGS[$folder]-}
        [[ $folder != "$current" && -n $slug ]] || continue
        [[ $(plan_refs "$slug" "$2") != "$(plan_refs "$slug" "$3")" ]] || continue
        UNSAFE[$folder]=1
        stop_plan "$folder" - "unexpected-refs: changed by the session of $current [no-push]"
    done
}

sync_folder() {
    local status line
    sync_plan "$1" 9<&- 2>"$WORK/sync.err"
    status=$?
    SYNC_ERROR='see the log'
    while IFS= read -r line; do
        printf '%s\n' "$line" >&2
        [[ -z $line ]] || SYNC_ERROR=${line#night git: }
    done <"$WORK/sync.err"
    if (( status == 0 )); then SLUGS[$1]=$SLUG TRACKS[$1]=$TRACK; fi
    return "$status"
}

revalidate() {
    local status
    git_revalidate "${SLUGS[$1]}" 9<&-
    status=$?
    (( status != 0 )) || return 0
    UNSAFE[$1]=1
    (( status != 2 )) || compromised "main, Git configuration or push destination changed before $1"
    stop_plan "$1" - 'unsafe-git: the plan failed revalidation [no-push]'
    return 1
}

# A changed dependency or CI file parks its feature for the morning.
apply_guards() {
    local found status id commit path
    found=$(guard_features "${SLUGS[$1]}" 9<&-)
    status=$?
    if (( status == 2 )); then
        compromised "main, Git configuration or push destination changed during the scan of $1"
    fi
    if (( status != 0 )); then
        REASON='guard-scan-failed: cannot scan the feature branches'
        return 1
    fi
    REASON='guard-scan-failed: cannot record a parked feature'
    while IFS=$'\t' read -r id commit path; do
        [[ -z $id ]] || park_feature "$1" "$id" "guard: commit $commit changes $path" || return 1
    done <<< "$found"
}

# Calls

admit_call() {
    local now
    may_continue || return 1
    now=$(date +%s) || { global_stop 'cannot read the clock'; BROKEN=1; return 1; }
    CALL_LIMIT=$((NIGHT_END - now))
    (( CALL_LIMIT <= CALL_SECONDS )) || CALL_LIMIT=$CALL_SECONDS
    if (( CALL_LIMIT <= 0 )); then
        halt_night "deadline: the night window ended at $END"
        return 1
    fi
    REMAINING=-
    [[ $BUDGET_MICRO != - ]] || return 0
    REMAINING=$((BUDGET_MICRO - SPENT))
    if (( REMAINING <= 0 )); then
        halt_night "budget: the spending cap of $BUDGET_USD USD is used up"
        return 1
    fi
}

# Save the snapshot that verification and recovery compare against.
begin_call() {
    local slug=${SLUGS[$2]}
    if ! { BASE=$(tracking_tip "$2") && HEADS=$(heads_of "$slug") && REFS=$(foreign_refs "$slug"); }; then
        UNSAFE[$2]=1
        stop_plan "$2" - 'unsafe-git: cannot snapshot the plan branches [no-push]'
        return 1
    fi
    TASKS=$(outcome_ids "$WORK/outcome" task)
    persist "begin-$1" "$2" "$3" "$BASE" \
        "remaining=$REMAINING main=$MAIN_OID entries=$5 park=$4 tasks=$TASKS heads=$HEADS"
}

call_session() {
    local folder=$1 subject=$2 base=$3 cost=- status
    may_continue || return 1
    run_child "$WORK/result" invoke "$4" "$5" "$CALL_LIMIT" "$REMAINING"
    status=$?
    [[ -z $INTERRUPTED ]] || return 1
    if ! { (( status == 0 )) && IFS=$'\t' read -r KIND cost <"$WORK/result" &&
           [[ $KIND =~ ^(ok|timeout|limit|auth|error)$ && $cost =~ ^(-|[0-9]{1,18})$ ]]; }; then
        KIND=internal cost=-
    fi
    # A halt for the transport kind is saved first: the journal has no other place for it.
    case $KIND in
        limit | auth) halt_night "$KIND: Claude reported a usage or authentication limit" ;;
        internal)
            halt_night 'session: the session boundary failed'
            global_stop 'the session boundary failed' ;;
    esac
    persist cost "$folder" "$subject" "$base" "$cost"
    if [[ $BUDGET_MICRO != - ]]; then
        if [[ $cost == - ]]; then
            halt_night 'budget: a call reported no cost under a spending cap'
        elif (( SPENT > BUDGET_MICRO )); then
            halt_night "budget: reported spending exceeds the cap of $BUDGET_USD USD"
        fi
    fi
}

transport_cause() {
    case $1 in
        timeout) printf 'timeout: the call exceeded its time limit' ;;
        limit) printf 'limit: Claude reported a usage limit' ;;
        auth) printf 'auth: Claude could not authenticate' ;;
        internal) printf 'session: the session boundary failed' ;;
        *) printf 'error: the call failed, was denied or returned a malformed result' ;;
    esac
}

# Compare main, configuration and branches with the snapshot taken before the call.
check_boundary() {
    local folder=$1 slug=${SLUGS[$1]} status after
    git_revalidate "$slug" 9<&-
    status=$?
    if (( status == 2 )); then
        compromised "main, Git configuration or push destination changed during $folder"
        unsafe "$folder" 'compromise: main, Git configuration or push destination changed'
        return 1
    elif (( status != 0 )); then
        unsafe "$folder" 'unsafe-git: the branches or worktrees of the plan failed revalidation'
        if checker "${TRACKS[$folder]}/$folder" --outcome >"$WORK/active" 2>/dev/null; then
            wave_state "$WORK/active" -
            [[ -z $ACTIVE ]] || unsafe "$folder" "wave-running: wave $ACTIVE is still marked as running"
        fi
        return 1
    fi
    after=$(foreign_refs "$slug") || after=unreadable
    [[ $after != "$2" ]] || return 0
    unsafe "$folder" 'unexpected-refs: branches outside the plan changed during its session'
    quarantine_changed_plans "$folder" "$2" "$after"
    return 1
}

verify_wave() {
    local folder=$1 wave=$2 base=$3 kind=$4 tip
    VERDICT='' RESULT=verified
    check_boundary "$folder" "$5" || return
    if ! read_outcome "$folder" "$WORK/after" || ! tip=$(tracking_tip "$folder"); then
        VERDICT='checker-error: cannot read the wave result'
    else
        wave_state "$WORK/after" "$wave"
        if [[ $WAVE_STOP != - ]]; then
            VERDICT="$WAVE_STOP: wave $wave recorded this stop"
        elif [[ $kind != ok && $kind != interrupted ]]; then
            VERDICT=$(transport_cause "$kind")
        elif [[ -n $ACTIVE ]]; then
            VERDICT="wave-running: wave $ACTIVE is still marked as running"
        elif [[ $tip == "$base" ]]; then
            VERDICT="no-progress: wave $wave left the tracking branch unchanged"
        elif [[ $WAVE_STATUS != done && $WAVE_STATUS != problem ]]; then
            VERDICT="no-progress: wave $wave is still $WAVE_STATUS"
        fi
    fi
    apply_guards "$folder" || VERDICT=${VERDICT:-$REASON}
}

parents_of() { night_git -C "$REPO" rev-list --parents -n 1 "$1"; }

# True when the tip is one commit on the base followed by its exact inverse.
reverted() {
    local tip child before after
    tip=$(tracking_tip "$1") && child=$(night_git -C "$REPO" rev-parse --verify -q "$tip^") &&
        before=$(night_git -C "$REPO" rev-parse --verify "$2^{tree}") &&
        after=$(night_git -C "$REPO" rev-parse --verify "$tip^{tree}") || return 1
    [[ $before == "$after" && $(parents_of "$tip") == "$tip $child" &&
       $(parents_of "$child") == "$child $2" ]] && check_plan "$1"
}

revert_child() {
    local folder=$1 child=$2 base=$3 track=${TRACKS[$1]} slug=${SLUGS[$1]}
    [[ $(night_git -C "$track" symbolic-ref HEAD) == "refs/heads/plan/$slug" &&
       $(night_git -C "$track" rev-parse --verify HEAD) == "$child" &&
       $(parents_of "$child") == "$child $base" ]] || return 1
    night_clean "$track" && night_tracking_paths "$base" "$child" "$folder" || return 1
    NIGHT_GIT_DEADLINE=1 night_git -C "$track" -c user.name='Wave Night' \
        -c user.email=wave-night@localhost -c commit.gpgsign=false \
        revert --no-edit "$child" >&2 9<&- || return 1
    reverted "$folder" "$base" && night_clean "$track" && git_revalidate "$slug" 9<&-
}

# Every selected entry is planned and the feature has a new task waiting to run.
scheduled() {
    local folder=$1 feature=$2 before=$4 kind id first second third fresh=''
    local -a wanted
    local -A planned=()
    read_outcome "$folder" "$WORK/after" || return 1
    while IFS=$'\t' read -r kind id first second third; do
        case $kind in
            wave) [[ $first != active ]] || return 1 ;;
            task) [[ ,$before, == *",$id,"* || $first != "$feature" || $third != todo ]] || fresh=1 ;;
            entry) [[ $first != planned ]] || planned[$id]=1 ;;
        esac
    done <"$WORK/after"
    IFS=, read -r -a wanted <<< "$3"
    for id in "${wanted[@]}"; do
        [[ ${planned[$id]+x} ]] || return 1
    done
    [[ -n $fresh ]]
}

judge_replan() {
    local folder=$1 feature=$2 base=$3 kind=$4 entries=$7 tasks=$8 tip limits status
    tip=$(tracking_tip "$folder") || { unsafe "$folder" 'unsafe-git: cannot read the tracking tip'; return; }
    if [[ $tip == "$base" ]]; then
        if [[ $kind == ok || $kind == interrupted ]]; then
            park_feature "$folder" "$feature" "entries=$entries: the re-plan made no change"
            RESULT=rejected
        else
            VERDICT=$(transport_cause "$kind")
        fi
        return
    fi
    if [[ $kind == interrupted ]] && reverted "$folder" "$base"; then
        park_feature "$folder" "$feature" "entries=$entries: the re-plan was reverted"
        RESULT=reverted
        return
    fi
    if [[ $(parents_of "$tip") != "$tip $base" ]]; then
        unsafe "$folder" 'ambiguous-replan: expected exactly one commit on the saved tip'
        return
    fi
    limits=$(checker "${TRACKS[$folder]}/$folder" --replan "$feature" --base "$base" \
        --max-tasks "$MAX_TASKS" 2>&1)
    status=$?
    if (( status == 1 )); then
        park_feature "$folder" "$feature" \
            "entries=$entries: the re-plan broke its limits: ${limits//$'\n'/; }" || return
        if ! revert_child "$folder" "$tip" "$base"; then
            unsafe "$folder" 'revert-failed: the rejected re-plan could not be reverted'
            return
        fi
        RESULT=reverted
    elif (( status != 0 )); then
        unsafe "$folder" 'checker-error: cannot check the re-plan limits'
        return
    elif ! check_plan "$folder"; then
        unsafe "$folder" "invalid-replan: $REASON"
        return
    elif ! scheduled "$folder" "$feature" "$entries" "$tasks"; then
        unsafe "$folder" 'invalid-replan: the selected entries have no new scheduled task'
        return
    else
        RESULT=verified
    fi
    [[ $kind == ok || $kind == interrupted ]] || VERDICT=$(transport_cause "$kind")
}

verify_replan() {
    local folder=$1 heads
    VERDICT='' RESULT=''
    check_boundary "$folder" "$5" || return
    heads=$(heads_of "${SLUGS[$folder]}") || heads=unreadable
    if [[ $heads != "$6" ]]; then
        unsafe "$folder" 'feature-refs-changed: a re-plan must not move feature branches'
    else
        judge_replan "$@"
    fi
    apply_guards "$folder" || VERDICT=${VERDICT:-$REASON}
}

# The end row carries a stop, so a lost stop row cannot cause a second launch.
close_call() {
    local call=$1 folder=$2 subject=$3 base=$4 kind=$5 tip wave=-
    # After a failed write the open call stays as evidence for the next start.
    [[ -z $BROKEN ]] || return 1
    tip=$(known_tip "$folder")
    [[ $call != wave ]] || wave=$subject
    if [[ -z $VERDICT ]]; then
        persist "end-$call" "$folder" "$subject" "$base" "$RESULT result=$tip kind=$kind"
        return
    fi
    persist "end-$call" "$folder" "$subject" "$base" "stop $VERDICT (result=$tip kind=$kind)" || return 1
    stop_plan "$folder" "$wave" "$VERDICT"
    return 1
}

run_wave() {
    local folder=$1 wave=$2 parked=$3 output status code detail cause='' prompt
    local -a gate=("${TRACKS[$1]}/$1" --gate "$2") parks=()
    if [[ $parked != - ]]; then
        IFS=, read -r -a parks <<< "$parked"
        gate+=(--park "${parks[@]}")
    fi
    output=$(checker "${gate[@]}")
    status=$?
    if (( status == 1 )); then
        while IFS=$'\t' read -r _ code detail; do
            cause+=${cause:+; }"$code: $detail"
        done <<< "$output"
        stop_plan "$folder" "$wave" "$cause"
        return 1
    elif (( status != 0 )) || [[ $output != ok ]]; then
        stop_plan "$folder" "$wave" "checker-error: the gate exited $status"
        return 1
    fi
    admit_call || { [[ -z $HALT ]] || skip_plan "$folder" "$wave"; return 1; }
    prompt="/wave-method:wave-run $folder $wave unattended"
    [[ $parked == - ]] || prompt+=" park $parked"
    begin_call wave "$folder" "$wave" "$parked" "$(outcome_ids "$WORK/outcome" entry)" || return 1
    call_session "$folder" "$wave" "$BASE" "$MODEL" "$prompt" || return 1
    verify_wave "$folder" "$wave" "$BASE" "$KIND" "$REFS"
    close_call wave "$folder" "$wave" "$BASE" "$KIND"
}

run_replan() {
    local folder=$1 feature=$2 entries=$3 prompt
    admit_call || { [[ -z $HALT ]] || skip_plan "$folder" -; return 1; }
    prompt="/wave-method:wave-plan $folder replan $feature unattended max $MAX_TASKS"
    begin_call replan "$folder" "$feature" - "$entries" || return 1
    call_session "$folder" "$feature" "$BASE" "$REPLAN_MODEL" "$prompt" || return 1
    verify_replan "$folder" "$feature" "$BASE" "$KIND" "$REFS" "$HEADS" "$entries" "$TASKS"
    close_call replan "$folder" "$feature" "$BASE" "$KIND"
}

# Scheduling

# A halt forbids calls only, so select from the journal without it.
select_next() {
    local view=$WORK/view/${STATE##*/} line event
    if [[ -z $HALT ]]; then
        choose "$1" "$WORK/outcome" 9<&-
        return
    fi
    mkdir -p -- "$WORK/view" || return 1
    while IFS= read -r line; do
        IFS=$'\t' read -r _ _ event _ <<< "$line"
        [[ $event == halt ]] || printf '%s\n' "$line"
    done <"$STATE" >"$view" || return 1
    STATE=$view choose "$1" "$WORK/outcome" 9<&-
}

# Perform one decision for a synchronized plan. Nonzero closes the plan for this run.
step() {
    local folder=$1 selection action subject detail tip wave=-
    revalidate "$folder" || return 1
    if ! apply_guards "$folder" || ! check_plan "$folder"; then
        stop_plan "$folder" - "$REASON"
        return 1
    fi
    if ! read_outcome "$folder" "$WORK/outcome"; then
        stop_plan "$folder" - 'checker-error: cannot read the plan outcome'
        return 1
    fi
    may_continue || return 1
    if ! selection=$(select_next "$folder"); then
        BROKEN=1
        global_stop 'cannot select the next action'
        return 1
    fi
    IFS=$'\t' read -r action subject detail <<< "$selection"
    case $action in
        stop) stop_plan "$folder" "$subject" "$detail"; return 1 ;;
        finish)
            tip=$(known_tip "$folder")
            note "finished $folder: $detail"
            persist finish "$folder" - "$tip" "$detail"
            return 1 ;;
        park) park_feature "$folder" "$subject" "entries=$detail: still failing after tonight's re-plan" ;;
        wave | replan)
            if [[ -n $HALT ]]; then
                [[ $action != wave ]] || wave=$subject
                skip_plan "$folder" "$wave"
                return 1
            fi
            if [[ $action == wave ]]; then
                run_wave "$folder" "$subject" "$detail"
            else
                run_replan "$folder" "$subject" "$detail"
            fi ;;
        *) BROKEN=1; global_stop "unknown selection: $selection"; return 1 ;;
    esac
}

visit() {
    local folder=$1 status
    if [[ ! ${SLUGS[$folder]+x} ]]; then
        sync_folder "$folder"
        status=$?
        if (( status != 0 )); then
            (( status != 2 )) ||
                compromised "main, Git configuration or push destination changed while syncing $folder"
            [[ ${TERMINAL[$folder]+x} ]] || stop_plan "$folder" - "sync-failed: $SYNC_ERROR"
            return
        fi
    fi
    [[ ! ${TERMINAL[$folder]+x} ]] || return 0
    while may_continue; do
        step "$folder" || return 0
    done
}

# Close the one call that a crash or reboot left open, against its saved snapshot.
reconcile() {
    local event folder subject base detail call token status refs
    local main='' entries=- tasks=- heads=-
    local -a tokens saved
    IFS=$'\t' read -r _ _ event folder subject base detail <<< "$PENDING"
    call=${event#begin-}
    note "recovering the interrupted $call $subject of $folder"
    if [[ $BUDGET_MICRO != - ]]; then
        if [[ -z $PENDING_COST || $PENDING_COST == - ]]; then
            halt_night 'budget: an interrupted call has no saved cost under a spending cap'
        elif (( SPENT > BUDGET_MICRO )); then
            halt_night "budget: reported spending exceeds the cap of $BUDGET_USD USD"
        fi
    fi
    [[ -n $PENDING_COST ]] || persist cost "$folder" "$subject" "$base" - || return
    read -r -a tokens <<< "$detail"
    for token in "${tokens[@]}"; do
        case $token in
            main=*) main=${token#*=} ;;
            entries=*) entries=${token#*=} ;;
            tasks=*) tasks=${token#*=} ;;
            heads=*) heads=${token#*=} ;;
        esac
    done

    VERDICT='' RESULT=''
    if [[ $main != "$MAIN_OID" ]]; then
        compromised "main differs from the interrupted call of $folder"
        unsafe "$folder" 'compromise: main changed since the interrupted call'
    else
        sync_folder "$folder"
        status=$?
        if (( status == 2 )); then
            compromised "main, Git configuration or push destination changed while recovering $folder"
            unsafe "$folder" 'compromise: main, Git configuration or push destination changed'
        elif (( status != 0 )) && [[ $SYNC_ERROR == 'wave active '* ]]; then
            unsafe "$folder" "wave-running: the interrupted $call left a running wave"
        elif (( status != 0 )); then
            unsafe "$folder" "recovery-failed: $SYNC_ERROR"
        else
            night_heads[refs/heads/plan/${SLUGS[$folder]}]=$base
            IFS=, read -r -a saved <<< "$heads"
            for token in "${saved[@]}"; do
                [[ $token == - ]] || night_heads[${token%@*}]=${token##*@}
            done
            refs=$(foreign_refs "${SLUGS[$folder]}") || refs=unreadable
            if [[ $call == wave ]]; then
                verify_wave "$folder" "$subject" "$base" interrupted "$refs"
            else
                verify_replan "$folder" "$subject" "$base" interrupted "$refs" "$heads" "$entries" "$tasks"
            fi
        fi
    fi
    close_call "$call" "$folder" "$subject" "$base" interrupted
}

# Publication and summary

push_result() {
    local oid=${night_heads[$2]-}
    [[ -n $oid ]] || oid=$(night_ref "$2") || return 1
    persist push "$1" "$2" "$oid" "$3"
}

publish_folder() {
    local folder=$1 slug=${SLUGS[$1]} status line failures=0
    publish "$slug" 9<&- 2>"$WORK/publish.err"
    status=$?
    while IFS= read -r line; do
        printf '%s\n' "$line" >&2
        case $line in
            'night git: published '*) push_result "$folder" "${line#night git: published }" ok ;;
            'night git: push failed: '*)
                failures=$((failures + 1))
                push_result "$folder" "${line#night git: push failed: }" 'failed: push rejected' ;;
            'night git: branch changed during publication: '*)
                failures=$((failures + 1))
                push_result "$folder" "${line#night git: branch changed during publication: }" \
                    'failed: branch changed' ;;
        esac
    done <"$WORK/publish.err"
    if (( status == 0 )); then
        PUBLISHED[$folder]=1
        return
    fi
    (( failures )) || push_result "$folder" "refs/heads/plan/$slug" 'failed: publication refused'
    (( status != 2 )) || compromised "main, Git configuration or push destination changed before publishing $folder"
}

finalize() {
    local folder pending=''
    [[ -z $PENDING ]] || IFS=$'\t' read -r _ _ _ pending _ <<< "$PENDING"
    for folder in "${FOLDERS[@]}"; do
        [[ -z $COMPROMISED ]] || return
        [[ ${SLUGS[$folder]+x} ]] || continue
        if [[ $folder == "$pending" || ${UNSAFE[$folder]+x} || ${TERMINAL[$folder]-} == *'[no-push]'* ]]; then
            note "not publishing $folder: its branches are unverified"
            continue
        fi
        publish_folder "$folder"
    done
}

summarize() {
    local folder state feature attention=0
    for folder in "${FOLDERS[@]}"; do
        state=${TERMINAL[$folder]-not finished}
        parked_ids "$folder"
        if [[ $state == review && ${#PARKS[@]} == 0 && ${PUBLISHED[$folder]+x} ]]; then
            note "$folder: ready for review"
            continue
        fi
        attention=1
        note "$folder: needs attention: $state"
        for feature in "${PARKS[@]}"; do
            note "$folder: parked $feature: ${PARKED[$folder,$feature]}"
        done
        [[ ${PUBLISHED[$folder]+x} ]] || note "$folder: not published"
    done
    [[ -z $HALT ]] || note "calls were halted: $HALT"
    if [[ -n $GLOBAL ]]; then
        note "stopped for safety: $GLOBAL"
        return 2
    fi
    if (( attention )) || [[ -n $INTERRUPTED ]]; then
        note 'the night needs attention'
        return 1
    fi
    if (( ${#FOLDERS[@]} == 0 )); then note 'the queue is empty'; else note 'all queued plans are ready for review'; fi
}

# Render the whole night's report, write it to REPORT_DIR and copy it into the log.
# Returns nonzero when the report could not be rendered or written.
report_night() {
    local code=$1 folder text line status
    local -a args=(--journal "$STATE" --night "$night_date" --window "$START-$END"
                   --repo "$REPO" --exit "$code")
    shift
    [[ -z $BUDGET_USD ]] || args+=(--budget "$BUDGET_USD")
    [[ -z $REPORT_DIR ]] || args+=(--out "$REPORT_DIR/$night_date.md")
    for folder in "${FOLDERS[@]}"; do
        args+=(--plan "$folder" "${SLUGS[$folder]-${MAIN_SLUGS[$folder]--}}")
    done
    for line in "$@"; do args+=(--note "$line"); done
    text=$(timeout -k 5s 120s python3 -I "$NIGHT/report.py" "${args[@]}" 9<&-)
    status=$?
    while IFS= read -r line; do printf 'night report: %s\n' "$line" >&2; done <<< "$text"
    (( status == 0 )) || note "the morning report could not be written (status $status)"
    return "$status"
}

# Run

validate_config
validate_locations
read_queue
config_hash=$(sha256sum <"$CONF") && queue_hash=$(sha256sum <"$QUEUE") || die 'cannot fingerprint the night'
identity="repo=$REPO config=${config_hash%% *} queue=${queue_hash%% *}"

# One lock on the clone's Git directory, held until the last push.
exec 9<"$REPO/.git" || die "cannot open $REPO/.git"
flock -n 9 || die "another night run holds the lock on $REPO/.git"
prepare_trees

now=$(date +%s) || die 'cannot read the clock'
span=$(window "$now")
case $? in
    0) ;;
    1) note "outside the night window $START-$END; nothing launched"; exit 0 ;;
    *) die 'cannot compute the night window' ;;
esac
IFS=$'\t' read -r night_date NIGHT_END <<< "$span"
STATE=$STATE_DIR/$night_date.tsv
REPORT_READY=1
load_state 9<&- || die "unusable night state: $STATE"
[[ -z $INIT_DETAIL || $INIT_DETAIL == "${identity//%/%25}" ]] ||
    die "repository, config or queue changed during the night $night_date: $STATE"
[[ $HALT != compromise:* ]] || die "the night $night_date was halted for safety: $HALT"

WORK=$(mktemp -d "${TMPDIR:-/tmp}/wave-night.XXXXXXXX") || die 'cannot create a temporary directory'
trap 'rm -rf -- "$WORK"' EXIT
trap 'interrupt SIGINT' INT
trap 'interrupt SIGTERM' TERM
trap 'interrupt SIGHUP' HUP

# Preflight: nothing below may call a model until all of it passes.
sync_main 9<&- || die 'cannot synchronize main with origin'
[[ ! $PUSH_URL =~ ^[a-zA-Z][a-zA-Z0-9+.-]*://[^/@]*:[^/@]*@ ]] ||
    die 'the origin push URL embeds a password, which sessions could read'
[[ -f $CHECKER ]] && python3 -I -c 'import json, sys
sys.exit(json.load(open(sys.argv[1], encoding="utf-8")).get("name") != "wave-method")' \
    "$ROOT/.claude-plugin/plugin.json" || die "the wave-method plugin or its checker is missing from $ROOT"
# The session probe ends with the configured check, here on the synchronized main.
run_child /dev/null probe_session
status=$?
if [[ -n $INTERRUPTED ]]; then
    note 'interrupted during preflight'
    report_night 1 "interrupted by $INTERRUPTED during preflight"
    exit 1
fi
(( status == 0 )) || die "preflight failed; no model call was made (PATH=$PATH)"
git_assert_main 9<&- || die 'the configured check changed the main checkout'

for folder in "${FOLDERS[@]}"; do
    night_outcome "$REPO/$folder" >/dev/null 2>&1 || continue
    for other in "${!MAIN_SLUGS[@]}"; do
        [[ ${MAIN_SLUGS[$other]} != "$night_slug" ]] ||
            die "queue entries share the plan slug $night_slug: $other, $folder"
    done
    MAIN_SLUGS[$folder]=$night_slug
done
[[ -n $INIT_DETAIL ]] || persist init - "$night_date" "$MAIN_OID" "$identity" || die "cannot persist the night state: $STATE"

if [[ -n $PENDING ]] && may_continue; then reconcile; fi
for folder in "${FOLDERS[@]}"; do
    may_continue || break
    visit "$folder"
done
finalize
summarize
code=$?
notes=()
[[ -z $GLOBAL ]] || notes+=("stopped for safety: $GLOBAL")
[[ -z $INTERRUPTED ]] || notes+=("interrupted by $INTERRUPTED; the next start recovers the open call")
if ! report_night "$code" "${notes[@]}" && (( code == 0 )); then code=1; fi
exit "$code"
