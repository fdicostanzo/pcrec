# reach_fake.sh -- sourced by run_sabotage_matrix.sh and reach_fake_all.sh:
# how a SAB_REACH probe is run, how its expect is matched, and the two FAKE
# COMPILERS that show a probe can fail. One definition for both callers.
# Needs TIMEOUT_BIN and CC. bash 3.2.
#
# A fake is a COPY of the clean tree whose build/pcrec* programs do what
# /usr/bin/true (or false) does -- print nothing, exit 0 (or 1) -- and append
# to $REACH_MARK, so that a probe which never runs a compiler is told apart
# from one that passes whatever the compiler says. A copy, not symlinks: a
# script that resolves its own path must stay inside it. A probe that reaches
# the compiler through build/libpcrec.a is NOT reached by a fake.

# reach_fake_tree CLEAN_TREE DST EXIT_STATUS -- built once, then reused. Built
# in a directory of its own and published as the link DST in one step: runs
# that share MECH_SCRATCH hold no common lock, and one that copied over another
# one's tree would put the real compiler back into it (review r440 F1).
reach_fake_tree() {
    [ -f "$2/.fake-ready" ] && return 0
    local f d n=0
    mkdir -p "${2%/*}" && d="$(mktemp -d "$2.XXXXXX")" || return 1
    # docs/ and studies/ are most of the bytes and no program writes into them
    for f in "$1"/* "$1"/.[!.]*; do
        [ -e "$f" ] || continue
        case "${f##*/}" in
            docs|studies) ln -s "$f" "$d/${f##*/}" ;;
            *) cp -R -p "$f" "$d/" ;;
        esac || return 1
    done
    for f in "$d"/build/pcrec*; do
        [ -f "$f" ] && [ -x "$f" ] || continue
        printf '#!/bin/sh\n: >> "${REACH_MARK:-/dev/null}"\nexit %d\n' "$3" > "$f" || return 1
        n=$((n + 1))
    done
    [ "$n" -gt 0 ] && : > "$d/.fake-ready" || return 1
    # the first to publish wins; -n: never into the directory the link names
    ln -sn "$d" "$2" 2>/dev/null
    [ -f "$2/.fake-ready" ]
}

# reach_probe_run TREE DIR LOG LIMIT PROBE -- the probe's exit status. It runs
# in DIR (made here): a probe that writes a file cannot write into TREE.
reach_probe_run() {
    mkdir -p "$2" || return 97
    (
        cd "$2" || exit 97
        TREE="$1" PCREC="$1/build/pcrec" REACH_TMP="$2" CC="$CC" \
            "$TIMEOUT_BIN" "$4" bash -c "$5"
    ) > "$3" 2>&1
}

# reach_expect_check LOG EXPECT -- one required line per line of EXPECT, ALL of
# them. A literal substring of the output; a line of DIGITS ONLY must be a whole
# line of it (blanks around it allowed: BSD wc pads), or `1` is met by `10`.
# Sets reach_want, reach_missing, reach_first_missing.
reach_expect_check() {
    local wantline found
    reach_want=0; reach_missing=0; reach_first_missing=""
    while IFS= read -r wantline; do
        [ -n "${wantline//[[:space:]]/}" ] || continue
        reach_want=$((reach_want + 1))
        found=1
        case "$wantline" in
            *[!0-9]*) grep -qF -- "$wantline" "$1" || found=0 ;;
            *) grep -qE "^[[:space:]]*${wantline}[[:space:]]*\$" "$1" || found=0 ;;
        esac
        [ "$found" = 1 ] && continue
        reach_missing=$((reach_missing + 1))
        [ -n "$reach_first_missing" ] || reach_first_missing="$wantline"
    done <<< "$2"
}

# reach_fake_check FAKES DIR LIMIT PROBE EXPECT -- the probe under FAKES/true
# and FAKES/false. Sets fake_true / fake_false (pass|fail|timeout), fake_reached
# (0|1) and fake_verdict: vacuous (passes both, and it ran a fake), unreached
# (no fake was run), one (passes one), honest.
reach_fake_check() {
    local which rc res tree limit="$3"
    [ "$limit" -gt 60 ] 2>/dev/null && limit=60
    fake_reached=0
    for which in true false; do
        rc=0
        # the tree itself, not its link: `find "$TREE"` does not follow one
        tree="$(cd "$1/$which" && pwd -P)" || return 1
        REACH_MARK="$2/$which.mark" reach_probe_run "$tree" "$2/$which" \
            "$2/$which.log" "$limit" "$4" || rc=$?
        reach_expect_check "$2/$which.log" "$5"
        res=fail
        [ "$rc" = 124 ] && res=timeout
        [ "$reach_missing" = 0 ] && res=pass
        [ -e "$2/$which.mark" ] && fake_reached=1
        eval "fake_$which=$res"
    done
    if [ "$fake_reached" = 0 ]; then fake_verdict=unreached
    elif [ "$fake_true$fake_false" = passpass ]; then fake_verdict=vacuous
    elif [ "$fake_true" = pass ] || [ "$fake_false" = pass ]; then fake_verdict=one
    else fake_verdict=honest
    fi
}
