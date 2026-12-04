# S3952 -- [CHECKERS] r164 R-14 (lane u2efix, 2026-12-04): a decline READER call is deleted: `start_pinned_applies` stops asking the `pinned` row
#
# [r165 R-8] SAB_REACH_POP aims at the witness itself (its case text or runner line), never a message or comment.
# Witness: tests/core/ (start_readers_check.py: PCREC_DSITE_PINNED is asked by no `pcrec_dfa_site_declines` call).
# SAME on every answer check while no product machine is emitted (r164 CHECKS-3), so only the structural check sees
# it; U2e-2 owes each site an answer-checked deletion plant.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3952
SAB_ID="S3952-decline-reader-deleted"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="core"
SAB_DESC='start_pinned_applies stops asking the pinned decline row (r164 R-14: a deleted decline reader call)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3952."
SAB_REACH_POP='tests/core/start_readers_check.py|^CALL = re\.compile\(r"pcrec_dfa_site_declines|1
tests/core/run_core_tests.sh|python3 -I "\$SCRIPT_DIR/start_readers_check\.py"|1'
SAB_COUNT=1
SAB_BEFORE='      .decline = { PCREC_DSITE_PINNED, CDR_SEL },'
SAB_AFTER='      /* SABOTAGE S3952: the pinned decline column initializer deleted */'
# re-aimed by u2e2b1 (U2e-2 R7, 2026-12-04, checkers.md R7): `pinned` moved from start_pinned_applies' literal call into its row's `.decline` column; the plant deletes that initializer
