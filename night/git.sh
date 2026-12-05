# Git operations for the night driver. Source from Bash.

declare -A night_paths=() night_tracks=() night_heads=() night_remote=()
declare -A night_ids=() night_worktrees=() night_blocked=()

night_git() {
    local -a prefix=()
    if [[ ${NIGHT_GIT_DEADLINE-} == 1 ]]; then prefix=(timeout -k 5s 60s); fi
    GIT_TERMINAL_PROMPT=0 GIT_ASKPASS=/bin/false SSH_ASKPASS=/bin/false GIT_SSH_COMMAND="${GIT_SSH_COMMAND:-ssh} -oBatchMode=yes" \
        "${prefix[@]}" git -c core.hooksPath=/dev/null -c credential.interactive=never -c push.followTags=false \
        -c remote.origin.mirror=false -c submodule.recurse=false \
        -c fetch.recurseSubmodules=false -c push.recurseSubmodules=no \
        -c maintenance.auto=false -c gc.auto=0 "$@"
}

night_network() {
    NIGHT_GIT_DEADLINE=1 night_git "$@"
}

night_git_error() {
    printf 'night git: %s\n' "$*" >&2
    return 1
}

night_config() {
    night_git -C "$REPO" config --null --list | night_git -C "$REPO" hash-object --stdin
}

night_clean() (
    local status marker path
    cd "$1" || return 1
    status=$(night_git status --porcelain=v1 --untracked-files=all) || return 1
    [[ -z $status ]] || { night_git_error "dirty worktree: $1"; return 1; }
    for marker in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD REBASE_HEAD rebase-apply rebase-merge sequencer BISECT_START index.lock; do
        path=$(night_git rev-parse --git-path "$marker") || return 1
        [[ ! -e $path ]] || { night_git_error "Git operation in progress: $1 ($marker)"; return 1; }
    done
)

night_ref() {
    night_git -C "$REPO" show-ref --verify --hash "$1"
}

night_worktree_list() {
    local line path='' ref='' blocked=0 complete=0
    night_worktrees=() night_blocked=()
    while IFS= read -r -d '' line; do
        case $line in
            'worktree '*) path=${line#worktree } ;;
            'branch '*) ref=${line#branch } ;;
            locked*|prunable*) blocked=1 ;;
            '')
                if [[ -n $ref ]]; then
                    [[ ! ${night_worktrees[$ref]+present} ]] || return 1
                    night_worktrees[$ref]=$path
                    night_blocked[$ref]=$blocked
                fi
                path='' ref='' blocked=0 ;;
            night-worktree-complete) complete=1 ;;
        esac
    done < <(night_git -C "$REPO" worktree list --porcelain -z && printf 'night-worktree-complete\0')
    (( complete ))
}

night_checkout() {
    local ref=$1 expected=$2 path actual tip
    path=${night_worktrees[$ref]-}
    [[ -n $path && ${night_blocked[$ref]} == 0 ]] || {
        night_git_error "missing or locked worktree for $ref"; return 1;
    }
    actual=$(cd "$path" && pwd -P) || return 1
    expected=$(cd "$expected" && pwd -P) || return 1
    [[ $actual == "$expected" ]] || { night_git_error "unexpected worktree for $ref: $path"; return 1; }
    [[ $(night_git -C "$path" symbolic-ref HEAD) == "$ref" ]] || return 1
    tip=$(night_ref "$ref") || return 1
    [[ $(night_git -C "$path" rev-parse --verify HEAD) == "$tip" ]] || return 1
    night_clean "$path"
}

git_assert_main() {
    local config
    config=$(night_config) || return 2
    if [[ -z ${MAIN_OID-} || $config != "$night_saved_config" ||
          $MAIN_OID != "$night_pinned_main" || ${PUSH_URL-} != "$night_pinned_url" ||
          $(night_ref refs/heads/main) != "$MAIN_OID" ||
          $(night_git -C "$REPO" symbolic-ref HEAD) != refs/heads/main ||
          $(night_git -C "$REPO" rev-parse --verify HEAD) != "$MAIN_OID" ]]; then
        night_git_error 'main, Git configuration or pinned destination changed'
        return 2
    fi
    night_clean "$REPO" || return 2
}

sync_main() {
    local remote_tip local_tip remotes ref oid symbolic
    MAIN_OID='' PUSH_URL=''
    night_paths=() night_tracks=() night_heads=() night_remote=()
    [[ $(night_git -C "$REPO" rev-parse --is-inside-work-tree) == true &&
       $(night_git -C "$REPO" symbolic-ref HEAD) == refs/heads/main &&
       -d $REPO/.git && ! -L $REPO/.git ]] || {
        night_git_error 'expected a standard clone checked out on main'; return 1;
    }
    night_clean "$REPO" || return 1
    remotes=$(night_git -C "$REPO" remote) || return 1
    [[ $remotes == origin ]] || { night_git_error 'expected origin as the only remote'; return 1; }
    PUSH_URL=$(night_git -C "$REPO" remote get-url --push --all origin) || return 1
    [[ -n $PUSH_URL && $PUSH_URL != *$'\n'* && $PUSH_URL != -* ]] || {
        night_git_error 'expected one origin push destination'; return 1;
    }
    night_pinned_url=$PUSH_URL
    night_saved_config=$(night_config) || return 1
    night_network -C "$REPO" fetch --prune --no-tags --no-write-fetch-head --no-recurse-submodules \
        origin '+refs/heads/*:refs/remotes/origin/*' >&2 || return 1
    remotes=$(night_git -C "$REPO" for-each-ref --format='%(refname) %(objectname) %(symref)' refs/remotes/origin/) || return 1
    while read -r ref oid symbolic; do
        [[ -n $ref && -z $symbolic ]] || continue
        night_remote[refs/heads/${ref#refs/remotes/origin/}]=$oid
    done <<< "$remotes"
    remote_tip=${night_remote[refs/heads/main]-}
    [[ -n $remote_tip ]] || { night_git_error 'origin/main is missing'; return 1; }
    local_tip=$(night_ref refs/heads/main) || return 1
    night_git -C "$REPO" merge-base --is-ancestor "$local_tip" "$remote_tip" || {
        night_git_error 'main is ahead of or divergent from origin/main'; return 1;
    }
    if [[ $local_tip != "$remote_tip" ]]; then
        night_git -C "$REPO" merge --ff-only "$remote_tip" >&2 || return 1
    fi
    MAIN_OID=$remote_tip night_pinned_main=$remote_tip
    git_assert_main
}

night_outcome() {
    local folder=$1 expected=${2-} outcome kind id state detail
    outcome=$(python3 -B "$CHECKER" --outcome "$folder") || return 1
    night_ids=() night_active=0 night_slug=''
    while IFS=$'\t' read -r kind id state detail; do
        case $kind in
            plan)
                [[ -z $night_slug && $id =~ ^[a-z0-9][a-z0-9-]*$ ]] || return 1
                night_slug=$id ;;
            feature)
                [[ $id =~ ^F[1-9][0-9]*$ && ! ${night_ids[$id]+present} ]] || return 1
                night_ids[$id]=1 ;;
            wave)
                if [[ $state == active ]]; then night_active=1; fi ;;
        esac
    done <<< "$outcome"
    [[ -n $night_slug && ( -z $expected || $night_slug == "$expected" ) ]] || {
        night_git_error "missing or mismatched plan slug: $folder"; return 1;
    }
}

night_features() {
    local slug=$1 include_remote=$2 prefix refs ref suffix id oid
    local -A seen=() all=()
    prefix=refs/heads/feat/$slug/
    refs=$(night_git -C "$REPO" for-each-ref --format='%(refname) %(objectname)' "${prefix%/}") || return 1
    while read -r ref oid; do
        [[ -n $ref ]] || continue
        all[$ref]=$oid
    done <<< "$refs"
    if (( include_remote )); then
        for ref in "${!night_remote[@]}"; do
            if [[ $ref == "$prefix"* || $ref == "${prefix%/}" ]]; then
                all[$ref]=${all[$ref]-${night_remote[$ref]}}
            fi
        done
    fi
    for ref in "${!all[@]}"; do
        suffix=${ref#"$prefix"}
        if [[ ! $suffix =~ ^(F[1-9][0-9]*)-[a-z0-9][a-z0-9-]*$ ]]; then
            night_git_error "invalid feature ref: $ref"; return 1
        fi
        id=${BASH_REMATCH[1]}
        if [[ ! ${night_ids[$id]+present} || ${seen[$id]+present} ]]; then
            night_git_error "unknown or duplicate feature ID in $ref"; return 1
        fi
        seen[$id]=1
        printf '%s\t%s\t%s\n' "$id" "$ref" "${all[$ref]}"
    done | LC_ALL=C sort -t $'\t' -k1.2,1n
}

night_move_ref() {
    local ref=$1 expected=$2 remote=$3 local_tip checkout
    local_tip=$(night_ref "$ref" 2>/dev/null) || local_tip=''
    checkout=${night_worktrees[$ref]-}
    if [[ -n $checkout ]]; then
        night_checkout "$ref" "$expected" || return 1
    elif [[ -e $expected || -L $expected ]]; then
        night_git_error "expected worktree path is occupied: $expected"; return 1
    fi
    if [[ -z $local_tip ]]; then
        [[ -n $remote ]] || return 1
        night_git -C "$REPO" update-ref "$ref" "$remote" '' || return 1
    elif [[ -n $remote && $local_tip != "$remote" ]]; then
        if night_git -C "$REPO" merge-base --is-ancestor "$local_tip" "$remote"; then
            if [[ -n $checkout ]]; then
                night_git -C "$checkout" merge --ff-only "$remote" >&2 || return 1
            else
                night_git -C "$REPO" update-ref "$ref" "$remote" "$local_tip" || return 1
            fi
        elif ! night_git -C "$REPO" merge-base --is-ancestor "$remote" "$local_tip"; then
            night_git_error "local and origin refs diverged: $ref"; return 1
        fi
    fi
}

night_task_heads() {
    local slug=$1 prefix refs ref oid tail id
    prefix=refs/heads/task/$slug/
    refs=$(night_git -C "$REPO" for-each-ref --format='%(refname) %(objectname)' "${prefix%/}") || return 1
    while read -r ref oid; do
        [[ -n $ref ]] || continue
        tail=${ref#"$prefix"}
        if [[ ! $tail =~ ^(F[1-9][0-9]*)-w[1-9][0-9]*-[A-Z][A-Z0-9]*$ ]]; then
            night_git_error "invalid task ref: $ref"; return 1
        fi
        id=${BASH_REMATCH[1]}
        [[ ${night_ids[$id]+present} ]] || return 1
        if [[ ${night_worktrees[$ref]+present} ]]; then
            night_checkout "$ref" "$WT/$slug-w${tail#*-w}" || return 1
        fi
        printf '%s\t%s\n' "$ref" "$oid"
    done <<< "$refs"
}

sync_plan() {
    local folder=$1 slug tracking heads id ref oid tip tasks remote
    SLUG='' TRACK='' PLAN_DIR=''
    git_assert_main || return $?
    [[ $folder =~ ^plans/[0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z0-9][a-z0-9-]*(/plan-[1-9][0-9]*)?$ ]] || {
        night_git_error "invalid plan folder: $folder"; return 1;
    }
    night_outcome "$REPO/$folder" || return 1
    slug=$night_slug
    unset 'night_paths[$slug]' 'night_tracks[$slug]'
    night_worktree_list || return 1
    tracking=refs/heads/plan/$slug
    TRACK=$WT/$slug-plan
    remote=${night_remote[$tracking]-}
    if [[ -z $remote ]] && ! night_ref "$tracking" >/dev/null 2>&1; then remote=$MAIN_OID; fi
    night_move_ref "$tracking" "$TRACK" "$remote" || return 1
    if [[ ! ${night_worktrees[$tracking]+present} ]]; then
        night_git -C "$REPO" worktree add -- "$TRACK" "plan/$slug" >&2 || return 1
        night_worktree_list || return 1
    fi
    night_checkout "$tracking" "$TRACK" || return 1
    PLAN_DIR=$TRACK/$folder
    night_outcome "$PLAN_DIR" "$slug" || return 1
    if (( night_active )); then night_git_error "wave active in $slug"; return 1; fi
    heads=$(night_features "$slug" 1) || return 1
    while IFS=$'\t' read -r id ref oid; do
        [[ -n $id ]] || continue
        night_move_ref "$ref" "$WT/$slug-$id" "${night_remote[$ref]-}" || return 1
    done <<< "$heads"
    tasks=$(night_task_heads "$slug") || return 1
    tip=$(night_ref "$tracking") || return 1
    night_tracking_paths "${remote:-$MAIN_OID}" "$tip" "$folder" || return 1
    git_assert_main || return $?
    night_heads[$tracking]=$tip
    for ref in "${!night_heads[@]}"; do
        if [[ $ref == "refs/heads/feat/$slug/"* || $ref == "refs/heads/task/$slug/"* ]]; then
            unset 'night_heads[$ref]'
        fi
    done
    while IFS=$'\t' read -r id ref oid; do
        [[ -n $id ]] || continue
        oid=$(night_ref "$ref") || return 1
        night_heads[$ref]=$oid
    done <<< "$heads"
    while IFS=$'\t' read -r ref oid; do
        [[ -n $ref ]] || continue
        night_heads[$ref]=$oid
    done <<< "$tasks"
    night_paths[$slug]=$folder night_tracks[$slug]=$TRACK SLUG=$slug
}

feature_heads() {
    [[ $1 =~ ^[a-z0-9][a-z0-9-]*$ ]] || return 1
    local slug=$1 folder=${night_paths[$1]-} track=${night_tracks[$1]-}
    [[ -n $folder && -n $track ]] || { night_git_error "plan not synchronized: $slug"; return 1; }
    night_outcome "$track/$folder" "$slug" || return 1
    night_features "$slug" 0
}

night_tracking_paths() {
    local old=$1 tip=$2 folder=$3 commits commit path complete=0
    while IFS= read -r -d '' path; do
        if [[ -z $path ]]; then
            complete=1
        elif [[ $path != "$folder/"* ]]; then
            printf 'night git: tracking commit changes path outside plan: %q\n' "$path" >&2
            return 1
        fi
    done < <(
        commits=$(night_git -C "$REPO" rev-list "$old..$tip") || exit 1
        while IFS= read -r commit; do
            [[ -n $commit ]] || continue
            night_git -C "$REPO" diff-tree --root -m -r --no-renames --no-commit-id --name-only -z "$commit" || exit 1
        done <<< "$commits"
        printf '\0'
    )
    (( complete ))
}

night_revalidate_plan() {
    [[ $1 =~ ^[a-z0-9][a-z0-9-]*$ ]] || return 1
    local slug=$1 folder=${night_paths[$1]-} track=${night_tracks[$1]-}
    local tracking=refs/heads/plan/$1 heads tasks tip id ref oid old
    local -A current=()
    [[ -n $folder && -n $track ]] || { night_git_error "plan not synchronized: $slug"; return 1; }
    night_worktree_list || return 1
    night_checkout "$tracking" "$track" || return 1
    night_outcome "$track/$folder" "$slug" || return 1
    if (( night_active )); then night_git_error "wave active in $slug"; return 1; fi
    heads=$(night_features "$slug" 0) || return 1
    tasks=$(night_task_heads "$slug") || return 1
    tip=$(night_ref "$tracking") || return 1
    current[$tracking]=$tip
    while IFS=$'\t' read -r id ref oid; do
        [[ -n $id ]] || continue
        if [[ ${night_worktrees[$ref]+present} ]]; then
            night_checkout "$ref" "$WT/$slug-$id" || return 1
        fi
        current[$ref]=$oid
    done <<< "$heads"
    while IFS=$'\t' read -r ref oid; do
        [[ -n $ref ]] || continue
        current[$ref]=$oid
    done <<< "$tasks"
    for ref in "${!night_heads[@]}"; do
        [[ $ref == "$tracking" || $ref == "refs/heads/feat/$slug/"* || $ref == "refs/heads/task/$slug/"* ]] || continue
        old=${night_heads[$ref]} oid=${current[$ref]-}
        if [[ -z $oid ]] || ! night_git -C "$REPO" merge-base --is-ancestor "$old" "$oid"; then
            night_git_error "saved branch deleted or rewound: $ref"; return 1
        fi
    done
    night_tracking_paths "${night_heads[$tracking]}" "$tip" "$folder" || return 1
    for ref in "${!current[@]}"; do
        night_heads[$ref]=${current[$ref]}
    done
}

git_revalidate() {
    local slug=$1
    [[ $slug =~ ^[a-z0-9][a-z0-9-]*$ ]] || return 1
    git_assert_main || return $?
    if ! night_revalidate_plan "$slug"; then
        unset 'night_paths[$slug]' 'night_tracks[$slug]'
        git_assert_main || return $?
        return 1
    fi
    git_assert_main
}

night_guard_path() {
    local path=$1 lower=${1,,} pattern
    case ${lower##*/} in
        package.json|package-lock.json|npm-shrinkwrap.json|yarn.lock|pnpm-lock.yaml|bun.lock*|\
        requirements*.txt|pyproject.toml|setup.py|setup.cfg|pipfile*|poetry.lock|uv.lock|\
        cargo.toml|cargo.lock|go.mod|go.sum|pom.xml|build.gradle*|*.csproj|*.sln|packages.lock.json|\
        gemfile*|composer.json|composer.lock|dockerfile*|.gitlab-ci.yml|jenkinsfile|azure-pipelines.yml)
            return 0 ;;
    esac
    case /$lower/ in
        */.github/workflows/*|*/.github/actions/*|*/.circleci/*|*/.buildkite/*) return 0 ;;
    esac
    for pattern in "${GUARD_EXTRA[@]}"; do
        [[ $path == $pattern ]] && return 0
    done
    return 1
}

night_guard_scan() {
    local id=$1 tip=$2 commits commit path complete=0
    local -A seen=()
    while IFS= read -r -d '' commit; do
        if [[ -z $commit ]]; then complete=1; break; fi
        while IFS= read -r -d '' path && [[ -n $path ]]; do
            if night_guard_path "$path" && [[ ! ${seen[$commit/$path]+present} ]]; then
                seen[$commit/$path]=1
                printf '%s\t%s\t%q\n' "$id" "$commit" "$path"
            fi
        done
    done < <(
        commits=$(night_git -C "$REPO" rev-list "$MAIN_OID..$tip") || exit 1
        while IFS= read -r commit; do
            [[ -n $commit ]] || continue
            printf '%s\0' "$commit"
            night_git -C "$REPO" diff-tree --root -c -r --no-renames --no-commit-id --name-only -z "$commit" || exit 1
            printf '\0'
        done <<< "$commits"
        printf '%s\0' "$tip"
        night_git -C "$REPO" diff --name-only --no-renames -z "$MAIN_OID...$tip" || exit 1
        printf '\0\0'
    )
    (( complete ))
}

guard_features() {
    local slug=$1 heads id ref oid
    git_assert_main || return $?
    heads=$(feature_heads "$slug") || return 1
    while IFS=$'\t' read -r id ref oid; do
        [[ -n $id ]] || continue
        night_guard_scan "$id" "$oid" || { night_git_error "guard scan failed: $ref"; return 1; }
    done <<< "$heads"
    git_assert_main
}

publish() {
    local slug=$1 heads id ref oid result=0
    local -a refs=("refs/heads/plan/$slug")
    git_revalidate "$slug" || return $?
    heads=$(feature_heads "$slug") || return 1
    while IFS=$'\t' read -r id ref oid; do
        [[ -n $id ]] || continue
        refs+=("$ref")
    done <<< "$heads"
    for ref in "${refs[@]}"; do
        git_assert_main || return $?
        if [[ $(night_ref "$ref") != "${night_heads[$ref]-}" ]]; then
            night_git_error "branch changed during publication: $ref"
            result=1
            continue
        fi
        if night_network -C "$REPO" push --porcelain --no-follow-tags --recurse-submodules=no \
            -- "$night_pinned_url" "$ref:$ref" >&2; then
            printf 'night git: published %s\n' "$ref" >&2
        else
            night_git_error "push failed: $ref"
            result=1
        fi
    done
    git_assert_main || return $?
    return "$result"
}
