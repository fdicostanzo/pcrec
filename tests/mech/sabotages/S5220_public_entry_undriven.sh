# S5220 -- lane oom2, 2026-12-23. The population of alloc_check.c W10: a public entry no row drives has to turn the check red.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5220
SAB_ID="S5220-public-entry-undriven"
SAB_FILE="lib/pcrec.h"
SAB_SUITES="resource"
SAB_DESC='lib/pcrec.h declares one more function (a listing made public) and no row of the public entries drives it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5220."
SAB_REACH_POP='tests/core/alloc_check.c|^static void public_entries|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='void pcrec_default_options(pcrec_options *opt);'
SAB_AFTER='void pcrec_default_options(pcrec_options *opt);
char *pcrec_axes_tsv(void);   /* SABOTAGE S5220 */'
