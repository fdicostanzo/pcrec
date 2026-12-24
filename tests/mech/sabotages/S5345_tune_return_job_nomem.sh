# S5345 -- [K244] a Job that cannot be allocated in a later run is told as the first run's size refusal (r341 F3).
SAB_ID="S5345-tune-return-job-nomem"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC='out of memory reads as "pattern too large"'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5345."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "(?:\p{L}{1,50} ){3}" -o - 2>&1 | grep -oE "built at --tune=min-size instead"'
SAB_REACH_EXPECT='built at --tune=min-size instead'
SAB_BEFORE='broke_say(emit_in, PCREC_BROKE_NOMEM); this_run->end = RUN_BROKEN; }'
SAB_AFTER='broke_say(emit_in, PCREC_BROKE_NOMEM); }   /* SABOTAGE S5345 */'
