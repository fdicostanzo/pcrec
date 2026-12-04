# S3893 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the checker build wraps its consumed side with the COMPILE gate (the host's start gate) instead of NONE: the UTF-8 checker gate (3.1) reverts
#
# Witness: tests/core/ (product_check.c's machine-fact block, vs the checker list; the lever-row section of run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3893
SAB_ID="S3893-checker-wrap-gated"
SAB_FILE="src/opt/dfamemo.c"
SAB_SUITES="core"
SAB_DESC='the checker build wraps its consumed side with the COMPILE gate (the host'"'"'s start gate) instead of NONE: the UTF-8 checker gate (3.1) reverts'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3893."
SAB_REACH_POP='tests/core/product_check.c|CK_UTF8 *}|4'
SAB_COUNT=1
SAB_BEFORE='        pcrec_nfa_wrap_unanchored(cx, bn, PCREC_WRAP_GATE_NONE);'
SAB_AFTER='        pcrec_nfa_wrap_unanchored(cx, bn, PCREC_WRAP_GATE_COMPILE);   /* SABOTAGE S3893 */'
