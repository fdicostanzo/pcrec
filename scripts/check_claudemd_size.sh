#!/usr/bin/env bash
# scripts/check_claudemd_size.sh -- CLAUDE.md files are ORIENTATION GUIDES, not
# history or notes (Frank, 2026-10-22). Claude Code auto-injects every
# CLAUDE.md on the path of a touched file, so a bloated one is paid for in
# every session that touches the directory. History, lessons, rationale and
# session notes belong in that directory's NOTES.md (not injected).
#
#   check_claudemd_size.sh --all      whole tree under ROOT (make test-claudemd-size)
#   check_claudemd_size.sh --all -v   also list each shape WARNING (default: a count)
#   check_claudemd_size.sh --staged   only CLAUDE.md files staged in the index,
#                                     judged by the STAGED content (pre-commit)
#
# ROOT defaults to the repo root; the env var CLAUDEMD_ROOT overrides it (the
# self-test's temp tree). Skipped by --all: .git/ (linked worktrees keep scratch there), worktrees/, build*/, third_party/,
# docs/dev/history/claude_md/ (the frozen 2026-10-21 de-bulk archive).
#
# SHAPE (D209): a directory guide is purpose + one line per file + a NOTES.md
# pointer. Mechanical findings per directory guide (not the root CLAUDE.md):
#   - a NOTES.md sits beside it but the guide never says "NOTES.md";
#   - the guide is over SHAPE_TARGET bytes (6 KB; hot-path guides exempt);
#   - a file or SUBDIRECTORY of the directory (not hidden, not CLAUDE.md/NOTES.md)
#     is not named in the guide, as a whole token (`a.c` is not named by `data.c`).
# For a guide in CONVERTED (below, added by the commit that converts it) a
# finding FAILS; for every other guide it is a WARNING, so unconverted guides
# do not red the suite.
# Exit 0 clean, 1 a file over its limit or a converted guide out of shape.
set -u

# THE LIMIT TABLE: first match wins; "path-glob  bytes" (1 KB = 1024).
limit_for() {
    case $1 in
        CLAUDE.md) echo 20480 ;;   # repo root: the working agreement, not a directory guide
        docs/CLAUDE.md|docs/dev/CLAUDE.md|docs/dev/lanes/CLAUDE.md|scripts/CLAUDE.md)
                   echo 4096 ;;    # hot path: every manager/lane session loads these (Frank, 2026-10-22)
        *)         echo 12288 ;;   # every directory guide
    esac
}

SHAPE_TARGET=6144
# CONVERTED: guides already in D209 shape; their shape findings fail.
is_converted() {
    case " ${CLAUDEMD_CONVERTED:-} " in *" $1 "*) return 0 ;; esac   # self-test lever
    case $1 in
        src/opt/CLAUDE.md) return 0 ;;
        tests/CLAUDE.md) return 0 ;;
        src/gen/CLAUDE.md) return 0 ;;
        src/core/CLAUDE.md) return 0 ;;
        src/parse/CLAUDE.md) return 0 ;;
        tests/memfn/CLAUDE.md) return 0 ;;
        tests/lookaround/CLAUDE.md) return 0 ;;
        memfn/CLAUDE.md) return 0 ;;
        memfn/include/CLAUDE.md) return 0 ;;
        memfn/src/CLAUDE.md) return 0 ;;
        memfn/tests/CLAUDE.md) return 0 ;;
        memfn/tests/g2n/CLAUDE.md) return 0 ;;
        memfn/tests/span_forms/CLAUDE.md) return 0 ;;
        memfn/data/CLAUDE.md) return 0 ;;
        memfn/data/cards/CLAUDE.md) return 0 ;;
        memfn/data/sets/CLAUDE.md) return 0 ;;
        memfn/docs/CLAUDE.md) return 0 ;;
        docs/summary/CLAUDE.md) return 0 ;;
        # one path per conversion commit, above
        __none__) return 0 ;;
        *) return 1 ;;
    esac
}

root=${CLAUDEMD_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null)}
[ -n "$root" ] || { echo "check_claudemd_size: no repo root" >&2; exit 2; }
mode=${1:-}; verbose=0; [ "${2:-}" = -v ] && verbose=1
rc=0

shape() {   # relpath bytes  -- prints one finding per line
    local rel=$1 bytes=$2 dir f g
    [ "$rel" = CLAUDE.md ] && return 0
    dir=$(dirname "$rel"); g="$root/$rel"
    [ -f "$g" ] || return 0
    if [ -f "$root/$dir/NOTES.md" ] && ! grep -q 'NOTES\.md' "$g"; then
        echo "no pointer to NOTES.md (one exists beside it)"
    fi
    if [ "$bytes" -gt "$SHAPE_TARGET" ] && [ "$(limit_for "$rel")" -gt 4096 ]; then
        echo "$bytes bytes, shape target $SHAPE_TARGET"
    fi
    # ONE git call and no other fork per directory: five forks per file took the whole-tree run over 100 s
    # at 8,000 files (2026-12-22)
    local text ign nl=$'\n'
    text=$(cat "$g")
    # generated, git-ignored entries (__pycache__, build outputs) are not the guide's files
    ign=$nl$(for f in "$root/$dir"/*; do printf '%s\0' "$dir/${f##*/}"; done |
        git -C "$root" check-ignore -z --stdin 2>/dev/null | tr '\0' '\n')$nl
    for f in "$root/$dir"/*; do
        if [ -d "$f" ]; then kind=subdirectory; elif [ -f "$f" ]; then kind=file; else continue; fi
        f=${f##*/}
        case $f in CLAUDE.md|NOTES.md) continue ;; esac
        case $ign in *"$nl$dir/$f$nl"*) continue ;; esac
        # whole-token match: not preceded by a name character or '/', not
        # followed by one (a sentence-final '.' is allowed)
        case $text in *"$f"*) ;; *) echo "$kind not named: $f"; continue ;; esac
        # (a quoted part of a bash regex is literal)
        [[ $text =~ (^|[^A-Za-z0-9_./-])"$f"($|[^A-Za-z0-9_.-]|\.($|[^A-Za-z0-9_])) ]] || echo "$kind not named: $f"
    done
}

nwarn=0; warnlist=
shape_report() {   # relpath bytes
    local out
    out=$(shape "$1" "$2")
    [ -n "$out" ] || return 0
    if is_converted "$1"; then
        while IFS= read -r l; do echo "check_claudemd_size: $1 shape: $l" >&2; done <<<"$out"
        rc=1
    else
        nwarn=$((nwarn + 1)); warnlist="$warnlist$(while IFS= read -r l; do echo "  $1: $l"; done <<<"$out")
"
    fi
}

report() {   # relpath bytes
    local lim; lim=$(limit_for "$1")
    if [ "$2" -gt "$lim" ]; then
        echo "check_claudemd_size: $1 is $2 bytes, limit $lim: move history/notes to NOTES.md in that directory (CLAUDE.md is orientation only)" >&2
        rc=1
    fi
    shape_report "$1" "$2"
    n=$((n + 1))
}

n=0
case $mode in
    --all)
        while IFS= read -r f; do
            report "${f#./}" "$(wc -c < "$root/$f" | tr -d ' ')"
        done < <(cd "$root" && find . \( -path ./.git -o -path ./worktrees -o -path './build*' -o -path ./third_party -o -path ./docs/dev/history/claude_md \) -prune \
                    -o -name CLAUDE.md -type f -print | LC_ALL=C sort)
        ;;
    --staged)
        while IFS= read -r f; do
            case $f in
                worktrees/*|build*|third_party/*|docs/dev/history/claude_md/*) continue ;;
                CLAUDE.md|*/CLAUDE.md) ;;
                *) continue ;;
            esac
            report "$f" "$(git -C "$root" show ":$f" | wc -c | tr -d ' ')"
        done < <(git -C "$root" diff --cached --name-only --diff-filter=ACMR)
        ;;
    *) echo "usage: check_claudemd_size.sh --all | --staged" >&2; exit 2 ;;
esac
if [ $nwarn -gt 0 ]; then
    echo "check_claudemd_size: WARNING: $nwarn unconverted guide(s) not in D209 shape (--all -v lists them)"
    [ $verbose -eq 1 ] && printf '%s' "$warnlist"
fi
[ $rc -eq 0 ] && echo "check_claudemd_size: $n CLAUDE.md file(s) within limits"
exit $rc
