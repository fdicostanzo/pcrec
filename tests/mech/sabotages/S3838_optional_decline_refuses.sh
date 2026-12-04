# S3838 -- [CHECKERS] U2c-2 (lane u2c2, 2026-12-03): the optional/mandatory split read wrong: an OPTIONAL machine's decline falls through to the mandatory arm and REFUSES (writing [SEL-1]'s record). Consequence by route: under --engine=dfa (and the hook's VM compile, which builds the machine itself) the compile refuses; under the DEFAULT auto route the refusal carries the overflow label, so the retry recompiles on the VM: a SILENT engine switch (RX_ENGINE "vm", an overflow WHY), answers unchanged (r160 CHECKS-7).
#
# Witness: tests/core/product_check.c's optional decline rows (core): the
# hook's compile refuses, rc != 0. (An internal error on the decline path is
# no longer laundered into a retry, r160 F-1: S3861 is that class's row.)
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3838
SAB_ID="S3838-optional-decline-refuses"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='dfa_decline never jumps to the decline frame: an optional overflow refuses the compile'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3838."
SAB_REACH_POP="tests/core/product_check.c|a\{26\}b\)\|\)a.,.*CK_OPTDECLINE|1
tests/core/product_check.c|a\{20\}b\)\|\)a.,.*CK_OPTDECLINE|1"
SAB_COUNT=1
SAB_BEFORE='        pcrec_frame_decline(cx);
    }'
SAB_AFTER='        /* SABOTAGE S3838: pcrec_frame_decline(cx) dropped */
    }'
