# S5215 -- lane oom2, 2026-12-23. K226 (the class: want of memory read as an answer about a file): `opendir` out of memory reads as "absent", so the refusal says there is no such analysis.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5215
SAB_ID="S5215-unread-directory-is-absent"
SAB_FILE="src/core/ksrc.c"
SAB_SUITES="resource"
SAB_DESC='a directory that could not be read for want of memory is reported as not holding the file'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5215."
SAB_REACH_POP='tests/core/alloc_check.c|"pcrec_compile with an analysis file"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    KsThere t = pcrec_ks_there(d != NULL);'
SAB_AFTER='    KsThere t = d ? (KsThere){ KS_THERE, 0 } : (KsThere){ KS_NOT_THERE, 0 };   /* SABOTAGE S5215 */'
