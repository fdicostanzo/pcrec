#!/usr/bin/env bash
# scripts/check_docs_subdir.sh -- D205 (owner docs-subdir-rule, 2026-12-06):
# a NEW file directly under docs/design/ or docs/dev/ goes into the
# subdirectory of its related family. Judged on the STAGED index, additions
# only; existing top-level files are grandfathered.
#
#   check_docs_subdir.sh --staged     judge `git diff --cached` (pre-commit)
#
# Judged: status A (also C) of a path matching docs/{design,dev}/<name>, and
# status R whose NEW path is top-level and whose OLD path was not in the same
# top-level dir (a rename INTO the top level; a rename within it is untouched).
# Admitted: a path matching a glob in scripts/docs_subdir_allow.txt (the
# exceptions; env PCREC_SUBDIR_ALLOW overrides the file, for the self-test), or
# a path named in PCREC_FAMILY_OF_ONE (space/comma-separated exact paths): the
# family-of-one escape. An env var, not a commit trailer, because pre-commit
# runs before the message exists; and not --no-verify, which would also skip
# the spec and size checks. The escape is per-path and printed when used.
# Exit 0 clean, 1 refused.
set -u
[ "${1:-}" = --staged ] || { echo "usage: check_docs_subdir.sh --staged" >&2; exit 2; }
root="$(git rev-parse --show-toplevel 2>/dev/null)" || { echo "check_docs_subdir: no repo" >&2; exit 2; }
here="$(dirname "$0")"
here="$(builtin cd "$here" && pwd)"
allow="${PCREC_SUBDIR_ALLOW:-$here/docs_subdir_allow.txt}"
[ -r "$allow" ] || { echo "check_docs_subdir: allowlist $allow unreadable" >&2; exit 2; }

top_re='^docs/(design|dev)/[^/]+$'
globs=()
while IFS= read -r line; do
    line="${line%%#*}"; line="${line%"${line##*[![:space:]]}"}"
    [ -n "$line" ] && globs+=("$line")
done < "$allow"

is_allowed() { local g; for g in "${globs[@]}"; do case $1 in $g) return 0;; esac; done; return 1; }
is_f1() { local f; for f in $(printf "%s" "${PCREC_FAMILY_OF_ONE:-}" | tr , " "); do [ "$f" = "$1" ] && return 0; done; return 1; }

rc=0
while IFS=$'\t' read -r st p1 p2; do
    case $st in
        A*) new=$p1 ;;
        C*) new=$p2 ;;
        R*) new=$p2
            # a rename inside the same top-level dir adds no new top-level file
            if printf '%s\n' "$p1" | grep -qE "$top_re" && [ "${p1%/*}" = "${new%/*}" ]; then continue; fi ;;
        *) continue ;;
    esac
    printf '%s\n' "$new" | grep -qE "$top_re" || continue
    if is_allowed "$new"; then continue; fi
    if is_f1 "$new"; then
        echo "check_docs_subdir: $new admitted as a FAMILY OF ONE (PCREC_FAMILY_OF_ONE); when a second related doc arrives, move both into a family dir (scripts/design_move)." >&2
        continue
    fi
    echo "check_docs_subdir: refused: new top-level file $new (D205, docs/dev/decisions.md)." >&2
    rc=1
done < <(git -C "$root" diff --cached --name-status -M --diff-filter=ACR)

if [ $rc -ne 0 ]; then
    d="$(git -C "$root" ls-files docs/design docs/dev | sed -nE 's|^(docs/(design\|dev)/[^/]+)/.*|\1|p' | sort -u | tr '\n' ' ')"
    echo "check_docs_subdir: put the file in the subdirectory of its related family. Existing family dirs: $d" >&2
    echo "check_docs_subdir: no family yet (a family of one)? Commit with PCREC_FAMILY_OF_ONE=\"<path> ...\" in the environment; the doc moves into a family dir when a second related doc arrives." >&2
    echo "check_docs_subdir: a tracker/hand-off/tool-written file belongs in scripts/docs_subdir_allow.txt (owner ruling needed)." >&2
fi
exit $rc
