# S5325 -- [K244] the second run takes the next smaller position, not the smallest.
SAB_ID="S5325-tune-return-one-step"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC='every position but size still refuses what min-size alone fits'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5325."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "(?:\p{L}{1,50} ){3}" -o - 2>&1 | grep -oE "built at --tune=min-size instead"'
SAB_REACH_EXPECT='built at --tune=min-size instead'
SAB_BEFORE='    small.tune = PCREC_TUNE_MIN_SIZE;'
SAB_AFTER='    small.tune = small.tune - 1;   /* SABOTAGE S5325 */'
