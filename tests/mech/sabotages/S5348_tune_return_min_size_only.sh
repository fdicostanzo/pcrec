# S5348 -- [K244] only min-size is asked, as if its artifact were always the smallest (r341 F1).
SAB_ID="S5348-tune-return-min-size-only"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial core"
SAB_DESC='patterns that fit at balanced or at max-speed alone are refused at the other positions'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5348."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "(?:\p{L}{1,50} ){3}" -o - 2>&1 | grep -oE "built at --tune=min-size instead"'
SAB_REACH_EXPECT='built at --tune=min-size instead'
SAB_BEFORE='    PCREC_TUNE_MIN_SIZE, PCREC_TUNE_BALANCED, PCREC_TUNE_MAX_SPEED
'
SAB_AFTER='    PCREC_TUNE_MIN_SIZE   /* SABOTAGE S5348 */
'
