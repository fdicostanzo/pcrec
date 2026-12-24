# S5253 -- lane oom2fix, 2026-12-23. review r318 F3, K226 class: a `stat` that failed for want of memory reads as "no such file", so the search goes on and the next directory's file of that name is compiled in, exit 0.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5253
SAB_ID="S5253-library-search-skips-unread"
SAB_FILE="src/core/ksrc.c"
SAB_SUITES="resource"
SAB_DESC='a file whose stat fails for want of memory is taken as absent, and a file of the same name in a later directory is used'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5253."
SAB_REACH_POP='tests/core/alloc_check.c|"a build whose library two directories hold"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    KsThere t = pcrec_ks_there(stat(path, &st) == 0);'
SAB_AFTER='    KsThere t = stat(path, &st) == 0 ? (KsThere){ KS_THERE, 0 } : (KsThere){ KS_NOT_THERE, 0 };   /* SABOTAGE S5253 */'
