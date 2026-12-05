# S3999 -- [CHECKERS] U2e-2 R5 (lane u2e2b1, 2026-12-04): the composed plant: (1) reduced and the (2) conjunct removed
#
# Witness: tests/core/ (product_check.c's facts block, the decline-row
# expectations, and run_core_tests.sh's decline-set rows under the levers).
#
# WHAT THE VERDICT READS (r170 CHECKSNEW-1, lane u2e2b1fix): DETECTED comes
# from half (1) ALONE: this plant's red lines are S3997's (98 product_check
# "decline site rev-end reads the wrong fact" lines and two decline-set rows)
# plus exactly two more. Those two are the COMPOSED witness, the row's named
# reason (the swap reaches a product artifact): the `- 0` decline-set rows
#   decline set: ab(?=cd)[cd\n]+$ (lever) LOCATE 'rev-end' ... revend_dist 4 (want 0)
#   decline set: x(?=ab)[ab\n]+$ (lever) ... revend_dist 4 (want 0)
# The matrix scores DETECTED/UNDETECTED only, so deleting or breaking those
# two rows leaves this row DETECTED: nothing guards the composed half today.
# The "conjunct removed ALONE is green" half was true only while rev-end's
# set held `resolves`; since u2e2b6 (r174 GENERAL-4) a lookbehind product
# takes rev-end and the conjunct removed alone is RED on its own row,
# S4250 (an internal error on `(?<=ab)c\s*$`). The general form, a
# row field naming the witness LINE the verdict must contain, is a plan row
# ([SAB-WITNESS-LINE]).
# ACTUAL red cells (KEEP=1 plant run, lane u2e2b6fix, at aa546f00d), core: 120 product_check lines "decline site rev-end reads the wrong fact" (60 in
# product_check 773/833, 60 in collide 752/812) and FIVE decline-set rows: `x(?=a\n)a$`, `[a-z]+@(?=x\n)x$` and
# `(?<=ab)c\s*$` (revend_dist), and the two composed rows `ab(?=cd)[cd\n]+$` / `x(?=ab)[ab\n]+$` now red as a COMPILE
# failure (`prime_pool_emit`: "a machine carries a start-index column (3 rows) that no machine role maps to a priming
# table"), NOT as a product artifact: the "(the swap reaches a product artifact)" in SAB_DESC no longer holds (r175 CHECKS-4).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3999
SAB_ID="S3999-marked-conjunct-composed"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='COMPOSED ((g)(2), r168 B2): rev-end set reduced to `resolves` AND the marked build erasure conjunct removed (the composed rows fail to COMPILE, prime_pool_emit; r175 CHECKS-4); the conjunct removed ALONE is S4250 (red since u2e2b6, r174 GENERAL-4)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3999."
SAB_REACH_POP='tests/core/run_core_tests.sh|^lever ab[(][?]=cd[)][[]cd\\n[]][+][$] - 0|1'
SAB_COUNT=1
SAB_BEFORE='    [PCREC_DSITE_REV_END]       = { "rev-end",       DFACT_PRIMED },'
SAB_AFTER='    [PCREC_DSITE_REV_END]       = { "rev-end",       DFACT_RESOLVES },   /* SABOTAGE S3999 (1 of 2) */'
SAB_FILE2="src/core/compile.c"
SAB_BEFORE2='    if (nfa->erased & ~accepted) return false;'
SAB_AFTER2='    (void)accepted;   /* SABOTAGE S3999 (2 of 2) */'
SAB_COUNT2=1
# re-anchored by u2e2b6 (r174 GENERAL-4, 2026-12-05): rev-end's set is `primed` alone (the `resolves` member deleted); the plant still REPLACES it by `resolves`
