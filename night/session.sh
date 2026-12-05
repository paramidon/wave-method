# Session isolation for the Linux night driver. Source from run.sh.

_session_error() {
    printf 'night session: %s\n' "$*" >&2
    return 2
}

_session_git() (
    local name
    for name in $(compgen -e); do
        case $name in GIT_*) unset "$name" ;; esac
    done
    export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
    git -C "$REPO" "$@"
)

_session_mounts() {
    local path entry ref_format gitdir="$REPO/.git"
    local -a runtime=(/usr /bin /sbin /lib /lib64)
    local -a etc=(/etc/resolv.conf /etc/hosts /etc/nsswitch.conf /etc/passwd
        /etc/group /etc/localtime /etc/ld.so.cache /etc/ssl/certs
        /etc/pki/tls/certs/ca-bundle.crt)
    local -a tool_paths

    session_mounts=(--die-with-parent --new-session --unshare-user
        --unshare-pid --unshare-ipc --unshare-uts --proc /proc --dev /dev
        --tmpfs /tmp --dir /tmp/wave-home --chdir "$REPO")
    IFS=: read -r -a tool_paths <<< "$PATH"
    if [[ $PATH == :* || $PATH == *: || $PATH == *::* || ${#tool_paths[@]} == 0 ]]; then
        _session_error 'PATH contains an empty directory'
        return 2
    fi
    for path in "$ROOT" "$REPO" "$WT" "${tool_paths[@]}"; do
        if [[ $path != /* || $path == / || $path == *$'\n'* || ! -d $path ]]; then
            _session_error "invalid mount directory: $path"
            return 2
        fi
        for entry in /tmp /proc /dev /etc /run /var/run; do
            if [[ $path == "$entry" || $path == "$entry/"* || $entry == "$path/"* ]]; then
                _session_error "mount overlaps a reserved path: $path"
                return 2
            fi
        done
    done
    for path in "${runtime[@]}" "${tool_paths[@]}" "$ROOT"; do
        [[ -d $path ]] || continue
        for entry in "$REPO" "$WT" "${STATE_DIR:-}" "${QUEUE:-}" "${HOME:-}"; do
            [[ -n $entry ]] || continue
            if [[ $entry == "${HOME:-}" && $path == "$entry/"* ]]; then
                continue
            fi
            if [[ $path == "$entry" || $path == "$entry/"* || $entry == "$path/"* ]]; then
                _session_error "read-only mount overlaps a private or writable path: $path"
                return 2
            fi
        done
        session_mounts+=(--ro-bind "$path" "$path")
    done
    for path in "${etc[@]}"; do
        if [[ -e $path ]]; then
            session_mounts+=(--ro-bind "$path" "$path")
        fi
    done
    if ref_format=$(_session_git config --local --get extensions.refStorage); then
        if [[ $ref_format != files ]]; then
            _session_error 'unsupported Git ref storage'
            return 2
        fi
    elif (( $? != 1 )); then
        _session_error 'cannot inspect Git ref storage'
        return 2
    fi
    if [[ ! -d $gitdir || -L $gitdir ||
          $(_session_git rev-parse --absolute-git-dir) != "$gitdir" ||
          -e $gitdir/objects/info/alternates || -L $gitdir/objects/info/alternates ||
          -e $gitdir/commondir || -L $gitdir/commondir ]]; then
        _session_error 'expected a local Git directory with files refs and no alternates'
        return 2
    fi
    session_mounts+=(--bind "$REPO" "$REPO" --bind "$WT" "$WT")
    for path in config hooks HEAD refs/heads; do
        if [[ ! -e $gitdir/$path || -L $gitdir/$path ]]; then
            _session_error "Git protection unavailable: $path"
            return 2
        fi
        session_mounts+=(--ro-bind "$gitdir/$path" "$gitdir/$path")
    done
    if [[ -L $gitdir/packed-refs ]]; then
        _session_error 'Git packed-refs is a symlink'
        return 2
    fi
    if [[ -e $gitdir/packed-refs ]]; then
        session_mounts+=(--ro-bind "$gitdir/packed-refs" "$gitdir/packed-refs")
    fi
    for path in plan feat task; do
        entry="$gitdir/refs/heads/$path"
        if [[ -L $entry ]] || ! mkdir -p -- "$entry"; then
            _session_error "cannot prepare Git refs namespace: $path"
            return 2
        fi
        session_mounts+=(--bind "$entry" "$entry")
    done
    # The new root is a writable tmpfs holding the parents of the mounts above, so a
    # write beside them (also through a project symlink) would succeed. Seal it last.
    session_mounts+=(--remount-ro /)
}

_session_box() (
    local mode=$1 seconds=$2 name credential=
    shift 2
    local -a session_mounts
    _session_mounts || return 125

    if [[ $mode == claude ]]; then
        if [[ -n ${ANTHROPIC_API_KEY:-} ]]; then
            credential=ANTHROPIC_API_KEY
        elif [[ -n ${CLAUDE_CODE_OAUTH_TOKEN:-} ]]; then
            credential=CLAUDE_CODE_OAUTH_TOKEN
        else
            _session_error 'missing Claude service credential'
            return 125
        fi
    else
        session_mounts+=(--unshare-net)
    fi

    # Preserve the credential by inheritance so it never appears in argv.
    for name in $(compgen -e); do
        if [[ $name != PATH && $name != "$credential" ]]; then
            unset "$name"
        fi
    done
    if [[ -n $credential ]]; then
        export "$credential"
        export CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1 DISABLE_UPDATES=1
    fi
    export PATH HOME=/tmp/wave-home LC_ALL=C.UTF-8
    export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_COUNT=4
    export GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/dev/null
    export GIT_CONFIG_KEY_1=gc.auto GIT_CONFIG_VALUE_1=0
    export GIT_CONFIG_KEY_2=user.name GIT_CONFIG_VALUE_2='Wave Night'
    export GIT_CONFIG_KEY_3=user.email GIT_CONFIG_VALUE_3=wave-night@localhost

    exec timeout -k 5s "$seconds" bwrap "${session_mounts[@]}" -- "$@" </dev/null
)

_session_settings() {
    local arg
    for arg in "${CHECK[@]}"; do
        if [[ ! $arg =~ ^[a-zA-Z0-9_./=,:+@%-]+$ ]]; then
            _session_error 'CHECK contains an empty argument or permission rule metacharacters'
            return 2
        fi
    done
    if (( ${#CHECK[@]} == 0 )); then
        _session_error 'CHECK is empty'
        return 2
    fi
    python3 -I -c '
import json
import sys
from pathlib import Path

settings = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
settings["permissions"]["allow"].append("Bash(" + " ".join(sys.argv[4:]) + ")")
settings["sandbox"]["filesystem"] = {"allowWrite": [sys.argv[2], sys.argv[3]]}
print(json.dumps(settings, separators=(",", ":")))
' "$NIGHT/permissions.json" "$REPO" "$WT" "${CHECK[@]}"
}

probe_session() {
    local tool version timeout_version help feature settings sentinel rc=0
    if [[ $OSTYPE != linux* || $EUID == 0 ]]; then
        _session_error 'requires Linux and an unprivileged service user'
        return 2
    fi
    for tool in timeout bwrap socat node claude git python python3 bash mkdir mktemp mkfifo rm head; do
        if ! command -v "$tool" >/dev/null; then
            _session_error "missing required executable: $tool"
            return 2
        fi
    done
    if [[ -z ${ANTHROPIC_API_KEY:-} && -z ${CLAUDE_CODE_OAUTH_TOKEN:-} ]]; then
        _session_error 'missing Claude service credential'
        return 2
    fi
    if ! timeout_version=$(timeout -k 5s 10s timeout --version) ||
        [[ $timeout_version != *"GNU coreutils"* ]]; then
        _session_error 'GNU timeout is required'
        return 2
    fi
    settings=$(_session_settings) || return 2
    if ! sentinel=$(mktemp /tmp/wave-probe.XXXXXXXX); then
        _session_error 'cannot create containment probe sentinel'
        return 2
    fi
    if ! printf '%s\n' sentinel >"$sentinel" ||
        ! _session_box offline 30s bash -c '
            set -u
            repo=$1; worktrees=$2; plugin=$3; sentinel=$4
            for directory in "$repo" "$worktrees"; do
                file=$(mktemp "$directory/.wave-probe.XXXXXXXX") || exit 1
                rm -- "$file" || exit 1
            done
            [[ ! -e $sentinel && ! -w $plugin && ! -w $repo/.git/HEAD &&
               ! -w $repo/.git/config && ! -w $repo/.git/refs/heads ]] || exit 1
            git rev-parse --verify refs/heads/main >/dev/null || exit 1
            for tool in bwrap node git python python3; do
                "$tool" --version >/dev/null || exit 1
            done
            socat -V >/dev/null || exit 1
            bwrap --unshare-user --unshare-net --ro-bind / / --proc /proc -- /bin/true
        ' bash "$REPO" "$WT" "$ROOT" "$sentinel" >/dev/null 2>&1 ||
        [[ $(<"$sentinel") != sentinel ]]; then
        rc=2
    fi
    rm -- "$sentinel" || return 2
    if (( rc != 0 )); then
        _session_error 'isolation unavailable or containment probe failed'
        return 2
    fi
    if ! version=$(_session_box offline 30s claude --version 2>/dev/null) ||
        [[ ! $version =~ ^([0-9]+)\.([0-9]+)\.([0-9]+) ]] ||
        ! (( BASH_REMATCH[1] > 2 || (BASH_REMATCH[1] == 2 &&
             (BASH_REMATCH[2] > 1 || (BASH_REMATCH[2] == 1 && BASH_REMATCH[3] >= 326))) )); then
        _session_error 'Claude Code 2.1.326 or later is required for sandbox settings'
        return 2
    fi
    if ! help=$(_session_box offline 30s claude --help 2>/dev/null); then
        _session_error 'Claude CLI help failed inside the sandbox'
        return 2
    fi
    for feature in print output-format permission-mode model max-budget-usd plugin-dir \
        setting-sources strict-mcp-config settings add-dir; do
        if [[ $help != *"--$feature"* ]]; then
            _session_error "Claude CLI does not support --$feature"
            return 2
        fi
    done
    if ! _session_box offline 30s claude --settings "$settings" --setting-sources user \
        --strict-mcp-config --version >/dev/null 2>&1; then
        _session_error 'Claude CLI sandbox settings probe failed'
        return 2
    fi
    run_check || return 2
}

run_check() {
    if ! _session_box offline "${CALL_SECONDS}s" "${CHECK[@]}" >/dev/null 2>&1; then
        _session_error 'offline CHECK failed or isolation could not start'
        return 2
    fi
}

invoke() (
    local model=$1 prompt=$2 seconds=$3 micro=$4 settings logs exit_code=0
    local stdout_reader stderr_reader main_before main_after
    local -a args
    if [[ ! $seconds =~ ^[1-9][0-9]*$ || ! $CALL_SECONDS =~ ^[1-9][0-9]*$ ]]; then
        _session_error 'invalid Claude timeout'
        return 2
    fi
    if (( seconds > CALL_SECONDS )); then
        seconds=$CALL_SECONDS
    fi
    settings=$(_session_settings) || return 2
    args=(claude -p "$prompt" --model "$model" --output-format json
        --plugin-dir "$ROOT" --setting-sources user --strict-mcp-config
        --settings "$settings" --permission-mode dontAsk)
    if [[ $micro != - ]]; then
        if [[ ! $micro =~ ^[1-9][0-9]*$ ]]; then
            _session_error 'invalid Claude budget in microdollars'
            return 2
        fi
        while (( ${#micro} < 7 )); do
            micro="0$micro"
        done
        args+=(--max-budget-usd "${micro:0:${#micro}-6}.${micro: -6}")
    fi
    args+=(--add-dir "$WT" "$ROOT")

    main_before=$(_session_git rev-parse --verify refs/heads/main) || return 2
    logs=$(mktemp -d /tmp/wave-result.XXXXXXXX) || return 2
    trap 'rm -rf -- "$logs"' EXIT
    mkfifo -- "$logs/out.pipe" "$logs/err.pipe" || return 2
    # Cap the private buffers. A writer exceeding a cap loses its pipe.
    head -c 4194304 <"$logs/out.pipe" >"$logs/out" &
    stdout_reader=$!
    head -c 65536 <"$logs/err.pipe" >"$logs/err" &
    stderr_reader=$!
    _session_box claude "${seconds}s" "${args[@]}" >"$logs/out.pipe" 2>"$logs/err.pipe" ||
        exit_code=$?
    wait "$stdout_reader" || return 2
    wait "$stderr_reader" || return 2
    main_after=$(_session_git rev-parse --verify refs/heads/main) || return 2
    if [[ $main_before != "$main_after" ]]; then
        _session_error 'main changed during Claude invocation'
        return 2
    fi
    if (( exit_code == 125 )); then
        _session_error 'Claude isolation could not start'
        return 2
    fi
    python3 -I "$NIGHT/result.py" "$exit_code" "$logs/err" <"$logs/out"
)
