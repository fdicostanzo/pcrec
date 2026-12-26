# S5325 -- [K244] an artifact of the second run stamps the position it was built at, not the one asked for.
SAB_ID="S5325-tune-return-stamps-min-size"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC='RX_TUNE reads min-size where the caller asked for another position'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5325."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "(?:\p{L}{1,50} ){3}" -o - 2>&1 | grep -oE "built at --tune=min-size instead"'
SAB_REACH_EXPECT='built at --tune=min-size instead'
SAB_BEFORE='this_run->tune_returned ? this_run->asked : defo.tune;'
SAB_AFTER='defo.tune;   /* SABOTAGE S5325 */'
