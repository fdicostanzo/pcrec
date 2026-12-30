# S5323 -- [K244] an allocation that fails in the second run is told as the first run's size refusal.
SAB_ID="S5323-tune-return-hides-nomem"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC='out of memory reads as "pattern too large"'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5323."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "(?:\p{L}{1,50} ){3}" -o - 2>&1 | grep -oE "built at --tune=min-size instead"'
SAB_REACH_EXPECT='built at --tune=min-size instead'
SAB_BEFORE='    else if (rc != 0 && err && run.end != RUN_BROKEN)'
SAB_AFTER='    else if (rc != 0 && err)   /* SABOTAGE S5323 */'
