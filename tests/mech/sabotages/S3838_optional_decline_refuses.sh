# S3838 -- [CHECKERS] U2c-2 (lane u2c2, 2026-12-03): the optional/mandatory split read wrong: an OPTIONAL machine's decline refuses the compile instead of jumping to its frame (the arm returns to the mandatory path). A pattern that compiles today would start failing because an optional machine did not fit.
#
# Witness: tests/core/product_check.c's optional decline rows (core): the
# hook's compile refuses, rc != 0.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3838
SAB_ID="S3838-optional-decline-refuses"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='dfa_decline never jumps to the decline frame: an optional overflow refuses the compile'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3838."
SAB_REACH_POP="tests/core/product_check.c|CK_OPTDECLINE|1"
SAB_COUNT=1
SAB_BEFORE='        pcrec_frame_decline(cx);
    }'
SAB_AFTER='        /* SABOTAGE S3838: pcrec_frame_decline(cx) dropped */
    }'
