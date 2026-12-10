# tests/lib/retired_gate.sh -- the ONE shape of "this on-demand identity gate
# is RETIRED" (run_atomic_identity.sh, run_backref_identity.sh,
# run_lookaround_identity.sh; [DD-14] wave A's ABI event moved every
# artifact's #define block, so no pre-module pin can be byte-identical).
#
# Retirement is a fact about the TREE (the guard greps src/), not about git
# or the oracle, so a gate calls this FIRST, before any skip or pinned-commit
# check: the answer must not depend on which tree state reaches which early
# exit (review r181 RETIRED-1).
#
# Contract (read by tests/mech/run_sabotage_matrix.sh, `^RETIRED:`):
#   - a `RETIRED:` banner on stderr (no `FAIL:` -- a retirement is not a
#     failed check), "checks passed: 0" / "checks failed: 0" on stdout;
#   - exit status 3 (RETIRED_RC), distinct from 0 (ran/skipped) and 1 (a
#     check failed): the on-demand make target still refuses, and no caller
#     can mistake it for a detection. The matrix scores it as skip class
#     `retired`, never a detection.
#
# Usage (after ROOT_DIR is set):
#   . "$ROOT_DIR/tests/lib/retired_gate.sh"
#   retired_gate "$ROOT_DIR" "<what the reference cannot be moved past, and the successor>"
RETIRED_RC=3
retired_gate() {
    local root="$1" why="$2"
    if grep -q 'PCREC_ERR_INTERNAL' "$root/src/gen/emit_dfa.c" 2>/dev/null; then
        echo "RETIRED: the subject tree carries [DD-14] wave A's ABI event (PCREC_ERR_INTERNAL in src/gen/emit_dfa.c), which changed every artifact's #define block; $why" >&2
        echo "checks passed: 0"
        echo "checks failed: 0"
        exit "$RETIRED_RC"
    fi
}
