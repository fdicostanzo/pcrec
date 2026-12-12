# tests/lib/list_files.sh -- the ONE lister for a check whose POPULATION is
# "the files of this tree matching X" (sh side; list_files.py is the python
# side, same rule). r181 POP-6 / gitfree3 R-1.
#
# WHY ONE HELPER: a check that lists files with `git ls-files` fails (or, worse,
# scans nothing and passes) in a tree with no .git: a mech plant tree is
# `git archive | tar -x`, and a stranger's `make test` runs from a release
# tarball. Three idioms had grown (find+sort; git with a find fallback;
# git only). The rule, in one place:
#   - ROOT is itself the TOP of a git work tree: `git ls-files -co
#     --exclude-standard` (tracked + untracked-not-ignored, so a lane's new
#     file is seen). A ROOT merely INSIDE some outer work tree (a plant tree
#     under a scratch dir in a repo) is NOT used: git would list the OUTER
#     repo's slice of it, which is not this tree.
#   - otherwise: `find` with ONE prune set (.git, worktrees, build* dirs).
#   - a mandatory FLOOR on the result: a short or empty listing is a FAIL,
#     never a vacuous pass (learnings.md section 3). Pick it near half the
#     measured population, with the date, at the call site.
# A bare `git ls-files` in a checker outside this helper is the thing to grep for.
#
# Usage:  list_files ROOT FLOOR ERE
#   prints the sorted ROOT-relative paths matching the extended regex ERE
#   (tested against the whole relative path); returns 0, or returns 1 after
#   printing `list_files: ...` on stderr when fewer than FLOOR paths match.
#
# EXACT PIN (D209 item 4): the floor catches a short or empty listing only. A
# check also states the EXACT count, kept in ONE hand-maintained table,
# tests/lib/populations.tsv (name, the walk in words, count; never derived from
# a walk): `list_files ROOT FLOOR ERE POPNAME` fails unless exactly the table's
# count of paths match; `pop_pin POPNAME GOT` does the same for a check's own
# walk. A lost file reds; an added one is one row edit. (list_files.py has the
# same two.)
POPULATIONS_TSV="$(dirname "${BASH_SOURCE[0]}")/populations.tsv"
pop_pin() {
    local want
    want="$(awk -F'\t' -v n="$1" '$1==n {print $3}' "$POPULATIONS_TSV")"
    if [ -z "$want" ]; then
        echo "population pin: no population named $1 in tests/lib/populations.tsv" >&2
        return 1
    fi
    if [ "$2" != "$want" ]; then
        echo "population pin: $1: walked $2, pinned $want in tests/lib/populations.tsv (a lost or new file: edit that row in the same change)" >&2
        return 1
    fi
}
list_files() {
    local root="$1" floor="$2" ere="$3" pop="${4:-}" top out n
    top="$(git -C "$root" rev-parse --show-toplevel 2>/dev/null || true)"
    if [ -n "$top" ] && [ "$(cd "$top" && pwd -P)" = "$(cd "$root" && pwd -P)" ]; then
        out="$(git -C "$root" ls-files -co --exclude-standard | grep -E -- "$ere" | LC_ALL=C sort)"
    else
        out="$(cd "$root" && find . -type d \( -name .git -o -name worktrees -o -name 'build*' \) -prune -o -type f -print \
               | sed 's|^\./||' | grep -E -- "$ere" | LC_ALL=C sort)"
    fi
    n="$(printf '%s\n' "$out" | grep -c .)"
    if [ "$n" -lt "$floor" ]; then
        echo "list_files: $n path(s) match /$ere/ under $root, below the floor $floor (a short or empty listing, not drift)" >&2
        return 1
    fi
    if [ -n "$pop" ]; then pop_pin "$pop" "$n" || return 1; fi
    printf '%s\n' "$out"
}
