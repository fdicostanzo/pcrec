# S3898 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the `product` row's admission gate; since U3 step 4a THE INVERSE PLANT
#
# Witness: tests/core/ (run_core_tests.sh's default-flip row: the default `pcrec` compiles (?<=ab)c to the DFA).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3898
SAB_ID="S3898-product-lever-ungated"
SAB_FILE="src/parse/ctxnode.c"
SAB_SUITES="core"
SAB_DESC='the `product` row admits NOTHING (t3_product_applies returns false): every default lookaround compile is back on the VM (U3 step 4a, the inverse of the ungated-lever plant)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3898."
# re-aimed by u3s2 (U3 step 2): the lever-off row became the deny row.
# re-aimed by u3flip (U3 step 4a, checkers.md r193 F15): the gate lost its
# lever term, so "ungated" has no plant; the row now plants the INVERSE (the
# new gate returning false), witnessed by the default-flip row.
SAB_REACH_POP='tests/core/run_core_tests.sh|default-flip|1'
SAB_COUNT=1
SAB_BEFORE='    return pcrec_look_product_body_ok(body);'
SAB_AFTER='    return (void)body, false;   /* SABOTAGE S3898 */'
# re-anchored by u2e2b1 (U2e-2 R3, 2026-12-04): the lever table's readers
