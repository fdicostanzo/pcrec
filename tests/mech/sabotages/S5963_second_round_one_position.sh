# S5963 -- [K278] the round that drops the prefilter asks only the position asked for, so the position decides again which patterns compile.
SAB_ID="S5963-second-round-one-position"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC='a pattern only balanced fits without its prefilter is refused at the other positions'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5963."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --tune=min-size --pattern "\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}(?!($(for i in $(seq 8592 8663); do printf "[\\\\p{L}\\\\x{%x}]" "$i"; done)))" -o - 2>&1 | grep -o "size cap retry, hybrid\|built at --tune=[a-z-]* instead"'
SAB_REACH_EXPECT='size cap retry, hybrid
built at --tune=balanced instead'
SAB_BEFORE='        if (at && (!dial || TUNE_RETURN[at - 1] == run.asked)) continue;'
SAB_AFTER='        if (at && (run.dial_spent || !dial || TUNE_RETURN[at - 1] == run.asked)) continue;   /* SABOTAGE S5963 */'
