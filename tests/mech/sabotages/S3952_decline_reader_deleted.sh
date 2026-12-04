# S3952 -- [CHECKERS] r164 R-14 (lane u2efix, 2026-12-04): a decline READER call is deleted: `start_pinned_applies` stops asking the `pinned` row
#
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
SAB_REACH_POP='src/core/internal.h|PCREC_DSITE_PINNED|1'
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_dfa_site_declines(fd, PCREC_DSITE_PINNED)) return false;'
SAB_AFTER='    /* SABOTAGE S3952: the pinned decline row is not asked */'
