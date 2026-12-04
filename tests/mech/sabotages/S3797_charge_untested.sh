# S3797 -- [CHECKERS] U2b r153 (lane gfu2bfix, 2026-12-03): every mid-closure charge site (payload and gchk interning, the closure buffer, tmemo_grow) ADDS to the subset budget without testing it (r153 CHARGE-UNTESTED, U2b's shape): only intern tests, so a closure grows without bound before any state interns.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Drilled on a scratch copy of the lane's tree
# (lane gfu2bfix, 2026-12-03): the k = 26 decline row red (out of memory under the check's ulimit, 2.1 s, ~2 GB) instead of the K7 refusal.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3797
#
# RE-AIMED (lane u2c2, 2026-12-03, r159 U-5): U2c-2 made `subset_charge`
# void and its test the one decline exit, so the add-only macro over three
# `(void)subset_charge(` calls no longer exists. The defect is planted where
# it now lives: the charge TESTS only when called from `intern` (a flag set
# around intern's one call), every mid-closure site adds and returns.
SAB_ID="S3797-charge-untested"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the mid-closure charge sites add to cx->subset_elems without testing the budget: only intern tests, so the k optional lookaheads family grows inside one closure until the allocator fails (under ulimit) instead of declining on K7'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3797."
SAB_REACH_POP="tests/core/product_check.c|a\{26\}b\)\|\)a.,.*CK_DECLINE \}|1
tests/core/product_check.c|a\{20\}b\)\|\)a.,.*CK_OPTDECLINE|1"
SAB_COUNT=1
SAB_BEFORE='static void subset_charge(Ctx *cx, const Dfa *d, long long n)
{
    cx->subset_elems += n;'
SAB_AFTER='static int sabotage_s3797_at_intern;
static void subset_charge(Ctx *cx, const Dfa *d, long long n)
{
    cx->subset_elems += n;
    if (!sabotage_s3797_at_intern) return; /* SABOTAGE S3797 */'
SAB_FILE2="src/ir/dfa.c"
SAB_COUNT2=1
SAB_BEFORE2='    subset_charge(cx, d, charge);
'
SAB_AFTER2='    sabotage_s3797_at_intern = 1; subset_charge(cx, d, charge); sabotage_s3797_at_intern = 0;
'
