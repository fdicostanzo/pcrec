# S3798 -- [CHECKERS] U2b r153 (lane gfu2bfix, 2026-12-03): the K7 charge test lets a MANDATORY machine run on past the budget instead of refusing at the charge (r153 CHARGE-UNTESTED, the mandatory half).
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Drilled on a scratch copy of the lane's tree
# (lane gfu2bfix, 2026-12-03): the k = 26 decline row red (out of memory under the check's ulimit); 1 line.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3798
#
# RE-AIMED (lane u2c2, 2026-12-03, r159 U-5): the `if (d->optional) return
# true;` line is gone (every cap is one `dfa_decline` call); the plant now
# skips K7's test for a mandatory machine at the charge itself.
SAB_ID="S3798-mandatory-no-refuse"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the K7 charge test applies to optional machines only: a mandatory build grows past K7 until the allocator fails instead of refusing'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3798."
SAB_REACH_POP="tests/core/product_check.c|a\{26\}b\)\|\)a.,.*CK_DECLINE \}|1"
SAB_COUNT=1
SAB_BEFORE='    if (cx->subset_elems > max_subset_elems)
        dfa_decline(cx, d, DK_K7,'
SAB_AFTER='    if (d->optional /* SABOTAGE S3798 */ && cx->subset_elems > max_subset_elems)
        dfa_decline(cx, d, DK_K7,'
