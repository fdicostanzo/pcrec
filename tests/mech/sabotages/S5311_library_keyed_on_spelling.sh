# S5311 -- lane inputfix, 2026-12-24. K247: the visited set is asked for the spelling, not the file.
# Witness: tests/rxtsource/run_rxtsource_tests.sh, the K247 rows.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5311
SAB_ID="S5311-library-keyed-on-spelling"
SAB_FILE="src/parse/rxt_source.c"
SAB_SUITES="rxtsource"
SAB_DESC='a library is looked up under the path as spelled: one that names itself by a detour is read again under each longer path'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5311."
SAB_REACH_POP='tests/rxtsource/run_rxtsource_tests.sh|lp_same "a|5'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        const char *key = file_key(&cl->root->arena, &by, rp, rreal, &klen);'
SAB_AFTER='        const char *key = rp; klen = strlen(rp);   /* SABOTAGE S5311 */'
