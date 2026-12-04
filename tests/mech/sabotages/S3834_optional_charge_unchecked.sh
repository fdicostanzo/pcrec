# S3834 -- [CHECKERS] U2c-2 (lane u2c2, 2026-12-03): an OPTIONAL machine's charge is never tested against K7 (the r153 CHARGE-UNTESTED optional half back: before U2c-2 the mid-closure sites discarded an optional overflow and the build ran on, k = 20 charged 116,389,636 = 2.42 x K7 and k = 26 ran out of memory).
#
# Witness: tests/core/product_check.c's two in-process optional decline rows
# (k = 26, k = 20), each pinned to cap < charged < 2 x cap (r159 U-4).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3834
SAB_ID="S3834-optional-charge-unchecked"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='subset_charge returns before any cap test for an optional machine: the optional match-here build of the k optional lookaheads family runs past K7 (charged >= 2 x cap, or out of memory under the row heap cap) instead of declining to its frame'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3834."
SAB_REACH_POP="tests/core/product_check.c|a\{26\}b\)\|\)a.,.*CK_OPTDECLINE|1
tests/core/product_check.c|a\{20\}b\)\|\)a.,.*CK_OPTDECLINE|1"
SAB_COUNT=1
SAB_BEFORE='static void subset_charge(Ctx *cx, const Dfa *d, long long n)
{
    cx->subset_elems += n;'
SAB_AFTER='static void subset_charge(Ctx *cx, const Dfa *d, long long n)
{
    cx->subset_elems += n;
    if (d->optional) return; /* SABOTAGE S3834 */'
