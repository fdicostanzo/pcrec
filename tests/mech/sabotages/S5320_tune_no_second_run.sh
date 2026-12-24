# S5320 -- [K244] no compile is run a second time at min-size: the fault itself (tuning.md §5.5¶2).
SAB_ID="S5320-tune-no-second-run"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC='a pattern too large at the position asked for is refused though min-size fits it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5320."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "(?:\p{L}{1,50} ){3}" -o - 2>&1 | grep -oE "built at --tune=min-size instead"'
SAB_REACH_EXPECT='built at --tune=min-size instead'
SAB_BEFORE='    return run->end == RUN_OVER_SIZE && opt->tune'
SAB_AFTER='    return false && run->end == RUN_OVER_SIZE && /* SABOTAGE S5320 */ opt->tune'
