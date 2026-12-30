# S5961 -- [K278] the drop does not wait for the other `--tune` positions: a pattern one of them fits loses its prefilter.
SAB_ID="S5961-overflowed-prefilter-dropped-first"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC='a pattern min-size fits with its prefilter ships without one, 4 to 35 times the instructions'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5961."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "(\p{L}{1,160}) \p{Lu}" -o - 2>&1 | grep -oE "built at --tune=min-size instead"'
SAB_REACH_EXPECT='built at --tune=min-size instead'
SAB_BEFORE='           (!s->dfa_disabled || s->dial_spent) &&'
SAB_AFTER='           (true || s->dial_spent) &&   /* SABOTAGE S5961 */'
