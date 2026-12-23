# S5157 -- K99 (lane oldcrash, 2026-12-23): a text built from another buffer's does
# not take that buffer's allocation failure, so a listing ships SHORT as if
# whole. Witness: alloc_check.c W10 rows whose text is built from parts
# (pcrec_axes_tsv, pcrec_syntax_families) and W5's post-loop trials.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5157
SAB_ID="S5157-nested-listing-failure-dropped"
SAB_FILE="src/core/sb.c"
SAB_SUITES="resource"
SAB_DESC='pcrec_sb_carry_oom does nothing, so a listing whose inner buffer ran out of memory is returned short as if whole'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5157."
SAB_REACH='"$TREE/build/pcrec" --list-limits | cut -f1 | grep -m1 PCREC_MAX_DFA_STATES_TABLE'
SAB_REACH_EXPECT='PCREC_MAX_DFA_STATES_TABLE'
SAB_COUNT=1
SAB_BEFORE='    if (src->oom) pcrec_sb_nomem(dst);'
SAB_AFTER='    (void)dst; (void)src;   /* SABOTAGE S5157 */'
