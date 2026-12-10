# S3893 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the checker build wraps its consumed side with the COMPILE gate (the host's start gate) instead of NONE: the UTF-8 checker gate (3.1) reverts
#
# Witness: tests/core/ (product_check.c's NULLABLE-host CK_UTF8 case `(?<=éé)x?`, r164 R-13 (lane u2efix): the gate built
# into the checker gives it a class axis and the case FAILs; run_utf8 seals E1 first, so the red is the gate's own effect,
# not the unsealed `nullable` ask r164 found; the four non-nullable cases stay green under this plant).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3893
SAB_ID="S3893-checker-wrap-gated"
SAB_FILE="src/opt/dfamemo.c"
SAB_SUITES="core"
SAB_DESC='the checker build wraps its consumed side with the COMPILE gate (the host'"'"'s start gate) instead of NONE: the UTF-8 checker gate (3.1) reverts'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3893."
SAB_REACH_POP='tests/core/product_check.c|x\?",.*, CK_UTF8 },|1'
SAB_COUNT=1
SAB_BEFORE='        pcrec_nfa_wrap_unanchored(cx, bn, PCREC_WRAP_GATE_NONE);'
SAB_AFTER='        pcrec_nfa_wrap_unanchored(cx, bn, PCREC_WRAP_GATE_COMPILE);   /* SABOTAGE S3893 */'
