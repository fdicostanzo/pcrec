# S3897 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the checker build's ADMISSION-COPY assert is inverted: it refuses every lookaround whose recorded row hosts the checker
#
# Witness: tests/core/ (product_check.c's machine-fact block, vs the checker list; the lever-row section of run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3897
SAB_ID="S3897-admission-assert-inverted"
SAB_FILE="src/opt/dfamemo.c"
SAB_SUITES="core"
SAB_DESC='the checker build'"'"'s ADMISSION-COPY assert is inverted: it refuses every lookaround whose recorded row hosts the checker'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3897."
SAB_REACH_POP='tests/core/product_check.c|CK_PRODUCT|40'
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_look_row_of(cx, c->look)->dfa_host != LOOK_DFA_CHECKER)'
SAB_AFTER='    if (pcrec_look_row_of(cx, c->look)->dfa_host == LOOK_DFA_CHECKER)   /* SABOTAGE S3897 */'
