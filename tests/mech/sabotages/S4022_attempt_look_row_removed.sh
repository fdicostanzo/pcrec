# S4022 -- [CHECKERS] r170 CHECKSNEW-6 (lane u2e2b1fix, 2026-12-04): R2's `attempt-look` admission row removed from analyses[]
#
# Witness: tests/core/ (run_core_tests.sh's attempt-look section: the
# declined shapes compile BYTE-IDENTICAL with and without -fno-long-lookaround-dfa (U3 step 4c; the lever before);
# without the row, `(?<=ab)c|^d` and five more of the nine lookbehind
# ATTEMPT_ROWS shapes move under the lever: "attempt-look: ... moves under
# the lever"). Checkers.md gate item 7 names this plant; its answer witness
# (`(?<=ab)c|^d`/`xabc` -> `3 4`) waits for (f).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4022
SAB_ID="S4022-attempt-look-row-removed"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="core"
SAB_DESC='the `attempt-look` row deleted from analyses[]: a BOT-family pattern with a product lookbehind is admitted to ENG_ATTEMPT again (R2)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4022."
# u3fix (K190): the attempt-look rows carry a want field (`-` = the deny's bytes), so the row ends ` -`.
SAB_REACH_POP='tests/core/run_core_tests.sh|^[(][?]<=ab[)]c[|]\^d -$|1'
SAB_COUNT=1
SAB_BEFORE='    { "attempt-look", forces_attempt_look, true, true, REC_NONE },'
SAB_AFTER='    /* SABOTAGE S4022: the attempt-look row removed */'
