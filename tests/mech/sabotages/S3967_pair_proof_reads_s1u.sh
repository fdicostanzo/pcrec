# S3967 -- [CHECKERS] r165 R-5 (lane u2stackfix, 2026-12-04): THE r164 R-1 REVERT. `pcrec_dfa_pair_matches_nothing` restored to its u2e text: the reverse machine's "every start dead" read as s0 and the s1u row only, not every start-index column row through `pcrec_dfa_interior_dead` (a primed reverse machine with row 0 dead and a live later row is proved empty).
#
# Witness: tests/core/start_readers_check.py (core, run_core_tests.sh's start-readers line): the EMPTY row's READS column allows `s0 +pcrec_dfa_interior_dead`; the revert reads s1u and drops the call. (product_check's never-match proof line is the behavioural witness of the same defect: S3949/S3950.)
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3967
SAB_ID="S3967-pair-proof-reads-s1u"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the never-match pair proof reads the reverse machine s0 and s1u only (the r164 R-1 defect, reverted), not every column row'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3967."
SAB_REACH_POP="tests/core/start_readers.tsv|pcrec_dfa_pair_matches_nothing	EMPTY	s0 \\+pcrec_dfa_interior_dead \\+pcrec_dfa_interior_dead|1"
SAB_COUNT=1
SAB_BEFORE='    if (fd->s0 < 0 && pcrec_dfa_interior_dead(fd)) return true;
    return rd->s0 < 0 && pcrec_dfa_interior_dead(rd);'
SAB_AFTER='    if (fd->s0 < 0) return true; /* SABOTAGE S3967: the u2e text */
    if (rd->s0 >= 0) return false;
    for (int u = 0; u < rd->natoms; u++)
        if (rd->s1u[u] >= 0) return false;
    return true;'
