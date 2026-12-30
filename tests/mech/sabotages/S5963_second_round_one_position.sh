# S5963 -- [K278] the round that drops the prefilter asks only the position asked for, so the position decides again which patterns compile.
SAB_ID="S5963-second-round-one-position"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC='a pattern only balanced fits without its prefilter is refused at the other positions'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5963."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}" -o - 2>/dev/null | grep -o "size cap retry, hybrid"'
SAB_REACH_EXPECT='size cap retry, hybrid'
SAB_BEFORE='        if (at && (!dial || TUNE_RETURN[at - 1] == run.asked)) continue;'
SAB_AFTER='        if (at && (run.dial_spent || !dial || TUNE_RETURN[at - 1] == run.asked)) continue;   /* SABOTAGE S5963 */'
