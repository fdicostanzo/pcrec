# S5324 -- [K244] the second run says the analysis note again.
SAB_ID="S5324-tune-return-note-twice"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC='one compile prints its analysis note twice'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5324."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "(?:\p{L}{1,50} ){3}" -o - 2>&1 | grep -oE "built at --tune=min-size instead"'
SAB_REACH_EXPECT='built at --tune=min-size instead'
SAB_BEFORE='        pcrec_find_resolve(&cx, attempt == 0 && !this_run->notes_said);'
SAB_AFTER='        pcrec_find_resolve(&cx, attempt == 0);   /* SABOTAGE S5324 */'
