# tests/lib/skip_without_git.sh -- the ONE shape of "this gate needs git
# history and this tree has none" (the identity gates that git-archive a
# pinned commit: run_recursion_identity.sh, run_atomic_identity.sh,
# run_backref_identity.sh).
#
# A mech plant tree is `git archive HEAD | tar -x` (MECH-2): no .git. In such
# a tree a pinned-commit gate cannot tell "no history here" from "the pin is
# wrong", and its generic FAIL scored every row naming it DETECTED for a
# reason unrelated to the plant (K35). So it SKIPs loudly instead: a `SKIP:`
# banner on stderr, "checks passed: 0 / checks failed: 0", exit 0. The mech
# driver reads the banner (`^SKIP:`) and scores the arm SKIPPED-no-git-history.
#
# Usage (after ROOT_DIR is set):
#   . "$ROOT_DIR/tests/lib/skip_without_git.sh"
#   skip_without_git "$ROOT_DIR" "<what the gate git-archives>"
# Returns normally when ROOT is inside a git work tree; otherwise exits 0.
#
# A gate that needs history for ONE section only (run_cpset_structure.sh's
# [1R] red demonstration) uses the predicate instead and skips just that
# section: `have_git_history ROOT || { echo "SKIP: [1R] ..." >&2; }`.
have_git_history() {
    git -C "$1" rev-parse --is-inside-work-tree >/dev/null 2>&1
}
skip_without_git() {
    local root="$1" what="$2"
    if ! have_git_history "$root"; then
        echo "SKIP: $root is not inside a git working tree at all (no .git found in any parent) -- this gate needs FULL GIT HISTORY to git-archive $what and cannot tell 'no history available here' from 'the pin itself is wrong' without one. Structurally unrunable inside a git-archive-only scratch tree (tests/mech/run_sabotage_matrix.sh's own MECH-2 shape); run it against a real checkout instead." >&2
        echo "checks passed: 0"
        echo "checks failed: 0"
        exit 0
    fi
}
