#!/usr/bin/env bash
# Source with NIGHT and STATE set by the caller.

window() {
    local instant=${1-} today clock night ending boundary day_offset=0
    local hhmm='^([01][0-9]|2[0-3]):[0-5][0-9]$'
    if [[ ! $instant =~ ^-?[0-9]+$ || ! ${START-} =~ $hhmm ||
          ! ${END-} =~ $hhmm || $START == "$END" ]]; then
        printf 'Invalid night window or epoch\n' >&2
        return 2
    fi
    local LC_ALL=C
    today=$(date -d "@$instant" +%F) || return 2
    clock=$(date -d "@$instant" +%H:%M) || return 2
    night=$today
    if [[ $START < $END ]]; then
        [[ $clock < $START || ! $clock < $END ]] && return 1
    elif [[ $clock < $END ]]; then
        night=$(date -u -d "$today 1 day ago" +%F) || return 2
    elif [[ $clock < $START ]]; then
        return 1
    else
        day_offset=1
    fi
    ending=$(date -u -d "$today +$day_offset day" +%F) || return 2
    boundary=$(date -d "$ending $END" +%s) || return 2
    date -d "$night $START" +%s >/dev/null || return 2
    printf '%s\t%s\n' "$night" "$boundary"
}

_state_snapshot() {
    local snapshot=$1 kind key value
    declare -gA TRIED=() PARKED=() TERMINAL=()
    declare -g SPENT=0 HALT= PENDING= PENDING_COST= INIT_BASE= INIT_DETAIL=
    while IFS=$'\t' read -r kind key value; do
        case $kind in
            init) INIT_BASE=$key INIT_DETAIL=$value ;;
            tried) TRIED["$key"]=1 ;;
            parked) PARKED["$key"]=$value ;;
            terminal) TERMINAL["$key"]=$value ;;
            spent) SPENT=$key ;;
            halt) HALT=$value ;;
            pending) PENDING=$value ;;
            pending-cost) PENDING_COST=$key ;;
        esac
    done <<< "$snapshot"
}

load_state() {
    local snapshot
    snapshot=$(python3 -I "$NIGHT/record.py" load "$STATE") || return 1
    _state_snapshot "$snapshot"
}

record() {
    if (( $# != 5 )); then
        printf 'record requires event, folder, subject, base and detail\n' >&2
        return 1
    fi
    local event=$1 folder=$2 subject=$3 base=$4 detail=$5 epoch row snapshot
    detail=${detail//%/%25}
    detail=${detail//$'\t'/%09}
    detail=${detail//$'\r'/%0D}
    detail=${detail//$'\n'/%0A}
    epoch=$(date +%s) || return 1
    printf -v row 'v1\t%s\t%s\t%s\t%s\t%s\t%s' \
        "$epoch" "$event" "$folder" "$subject" "$base" "${detail:--}"
    snapshot=$(python3 -I "$NIGHT/record.py" append "$STATE" <<< "$row") || return 1
    _state_snapshot "$snapshot"
    printf '%s\n' "$row" >&2
}

choose() {
    local outcome
    if [[ ! -f $2 || ! -r $2 ]] || IFS= read -r -d '' outcome < "$2"; then
        # A missing file or NUL byte is malformed, regardless of the other rows.
        outcome=
    fi
    python3 -I "$NIGHT/record.py" choose "$STATE" "$1" "$2" <<< "$outcome"
}
