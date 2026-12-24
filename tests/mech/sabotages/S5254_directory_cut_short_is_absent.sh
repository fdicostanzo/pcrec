# S5254 -- lane oom2fix, 2026-12-23. review r318 F3, K226 class: a `readdir` that failed for want of memory reads as the end of the directory, so an analysis file that shadows a built-in table is passed over and the built-in one used, exit 0.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5254
SAB_ID="S5254-directory-cut-short-is-absent"
SAB_FILE="src/core/ksrc.c"
SAB_SUITES="resource"
SAB_DESC='a directory whose listing is cut short for want of memory is taken as not holding the file'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5254."
SAB_REACH_POP='tests/core/alloc_check.c|"pcrec_compile, an analysis file that shadows a built-in one"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    t = pcrec_ks_there(e != NULL);'
SAB_AFTER='    t = e ? (KsThere){ KS_THERE, 0 } : (KsThere){ KS_NOT_THERE, 0 };   /* SABOTAGE S5254 */'
