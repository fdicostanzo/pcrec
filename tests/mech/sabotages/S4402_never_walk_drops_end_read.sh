# S4402 -- K178 (lane k178fix, 2026-12-06): THE DANGEROUS DIRECTION. The forward run walk stops reading the END view's accept, so a machine whose accepts are read only at the end of the subject (`a\z`, `abc$`) is "proved" never-matching: a static NOMATCH, a wrong answer on every subject that matches
# Detectors: the corpus answers (test-corpus: every end-anchored block's `m` lines, tests/assertions/never_reach.rxt's controls among them) and tests/core/product_check.c's never-match line (a case with a positive subject called empty).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4402
SAB_ID='S4402-never-walk-drops-end-read'
SAB_FILE='src/ir/dfa.c'
SAB_SUITES='harness core'
SAB_HARNESS_TARGET="tests/assertions/never_reach.rxt"
SAB_DESC='the forward run walk ignores accepts read in the END view, so end-anchored patterns that match are declared never-matching'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4402.'
SAB_REACH='"$PCREC" --features all -p rx -o r.c --pattern "a\\z" && grep -q "_DFA_SCAN" r.c && ! grep -q "_DFA_SCAN *\"empty\"" r.c && echo REACH-END-READ'
SAB_REACH_EXPECT='REACH-END-READ'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                hit |= rd(d, dr_endview(d, s), 0);'
SAB_AFTER='                (void)dr_endview;   /* SABOTAGE S4402 */'
