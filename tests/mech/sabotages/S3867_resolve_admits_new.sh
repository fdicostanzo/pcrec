# S3867 -- [CHECKERS] U2d (lane u2d, 2026-12-03): the RESOLVE phase admits new accepts (ADMIT instead of NO_NEW) with a twin that keeps every entry: a start below search_from is reported
#
# Witness: tests/core/product_check.c (vs libpcre2; count rows read the build trace).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3867
SAB_ID="S3867-resolve-admits-new"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the RESOLVE phase admits new accepts (ADMIT instead of NO_NEW) with a twin that keeps every entry: a start below search_from is reported'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3867."
SAB_REACH_POP="tests/core/product_check.c|\(\?<!ab\)b\+|1"
SAB_COUNT=1
SAB_BEFORE='            if (nfa->st[o->list[i]].k == N_ACCEPT) {'
SAB_AFTER='            if (1) { /* SABOTAGE S3867 */'
SAB_FILE2="src/ir/dfa.c"
SAB_COUNT2=1
SAB_BEFORE2='    rm.adm = ACC_NO_NEW;'
SAB_AFTER2='    rm.adm = ACC_ADMIT; /* SABOTAGE S3867 */'
