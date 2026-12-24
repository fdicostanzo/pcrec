# S5312 -- lane inputfix, 2026-12-24. K247: the key drops the directory of a link.
# Witness: tests/rxtsource/run_rxtsource_tests.sh, the K247 row of a link whose own lib line resolves beside it (the `lp_same` rows stay green).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5312
SAB_ID="S5312-linked-library-loses-its-lib-lines"
SAB_FILE="src/parse/rxt_source.c"
SAB_SUITES="rxtsource"
SAB_DESC='a library reached through a link in another directory counts as read, so the lib line that resolves beside the link is never followed'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5312."
SAB_REACH_POP='tests/rxtsource/run_rxtsource_tests.sh|"\$LP/e_fwd\.rxt" -o|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        const char *key = file_key(&cl->root->arena, &by, rp, rreal, &klen);'
SAB_AFTER='        const char *key = rreal; klen = strlen(rreal);   /* SABOTAGE S5312 */'
