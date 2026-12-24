# S5313 -- lane inputfix, 2026-12-24. K247: a file read under a second key gives its names again.
# Witness: tests/rxtsource/run_rxtsource_tests.sh, the K247 rows.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5313
SAB_ID="S5313-linked-library-defines-twice"
SAB_FILE="src/parse/rxt_source.c"
SAB_SUITES="rxtsource"
SAB_DESC='the second reading of a linked library enters its definitions again, and the build is refused as defining them twice'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5313."
SAB_REACH_POP='tests/rxtsource/run_rxtsource_tests.sh|lp_same "a|5'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!closure_read(cl, s->real, s->sha256)) return 0;'
SAB_AFTER='    closure_read(cl, s->real, s->sha256);   /* SABOTAGE S5313 */'
